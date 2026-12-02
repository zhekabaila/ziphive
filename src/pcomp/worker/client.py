"""Klien Worker: REGISTER, terima TASK, kirim RESULT (PLAN.md P4-T3)."""

from __future__ import annotations

import contextlib
import logging
import os
import queue
import socket
import sys
import threading
import time
from collections.abc import Callable, Mapping
from typing import Any

from pcomp import constants
from pcomp.compressor import TaskResult
from pcomp.config import WorkerConfig
from pcomp.metrics.system import ProcessSampler
from pcomp.net import close_quietly, connect_with_retry, recv_msg, send_msg, tune_socket
from pcomp.nodeinfo import collect_node_info
from pcomp.protocol import MessageType, ProtocolError, make_header, validate_message
from pcomp.tasks import Task
from pcomp.worker.executor import Executor
from pcomp.worker.heartbeat import HeartbeatSender

logger = logging.getLogger(__name__)


def parse_master_address(value: str) -> tuple[str, int]:
    """Urai `host:port` dan validasi rentang port."""
    host, separator, raw_port = value.rpartition(":")
    if not separator or not host or not raw_port:
        raise ValueError(f"alamat Master harus host:port, diterima '{value}'")
    try:
        port = int(raw_port)
    except ValueError as exc:
        raise ValueError(f"port tidak valid pada '{value}'") from exc
    if not 1 <= port <= 65535:
        raise ValueError(f"port {port} di luar rentang 1-65535")
    return host, port


def build_register_header(
    worker_id: str,
    *,
    hostname: str | None = None,
    cores: int = 0,
    procs: int,
    version: int = constants.PROTOCOL_VERSION,
    info: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Header REGISTER sesuai PROTOCOL.md bagian 2; `v` dan `version` bernilai sama.

    Spesifikasi mesin diisi `collect_node_info`; `info` dapat menimpanya pada test.
    """
    meta: dict[str, Any] = collect_node_info(hostname)
    if info is not None:
        meta.update(info)
    header = make_header(
        MessageType.REGISTER,
        worker_id=worker_id,
        hostname=hostname or str(meta["hostname"]),
        cores=int(cores) if cores > 0 else int(meta["cores"]),
        procs=procs,
        version=version,
        cpu_logical=int(meta["cpu_logical"]),
        cpu_model=str(meta["cpu_model"]),
        ram_total_mb=int(meta["ram_total_mb"]),
        os=str(meta["os"]),
        python=str(meta["python"]),
    )
    header["v"] = version
    return header


def build_result_header(task: Task, result: TaskResult) -> dict[str, Any]:
    """Header RESULT; payload terkompresi dikirim terpisah."""
    return make_header(
        MessageType.RESULT,
        task_id=task.task_id,
        ok=result.ok,
        orig_size=task.length,
        comp_size=result.comp_size,
        sha256_in=result.sha256,
        compute_sec=round(result.compute_sec, 6),
        error=result.error,
    )


class WorkerClient:
    """Satu Worker: koneksi ke Master, pool kompresi, dan pengiriman hasil."""

    def __init__(
        self,
        config: WorkerConfig,
        *,
        protocol_version: int = constants.PROTOCOL_VERSION,
        hostname: str | None = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.config = config
        self.protocol_version = protocol_version
        self.hostname = hostname or socket.gethostname()
        self.clock = clock
        self._sock: socket.socket | None = None
        self._send_lock = threading.Lock()
        self._inflight: dict[int, Task] = {}
        self._inflight_lock = threading.Lock()
        self._stop = threading.Event()
        self._completed = 0
        # Alasan keluar terakhir, dipakai CLI dan log agar penyebab tidak hilang.
        self.exit_reason = ""

    # -- bantu -----------------------------------------------------------
    def send_frame(self, header: dict[str, Any], payload: bytes = b"") -> None:
        """Kirim satu frame; semua thread memakai satu lock kirim."""
        sock = self._sock
        if sock is None:
            raise ConnectionError("socket Worker belum terhubung")
        with self._send_lock:
            send_msg(sock, header, payload)

    def inflight_count(self) -> int:
        with self._inflight_lock:
            return len(self._inflight)

    def send_heartbeat(self, header: dict[str, Any]) -> None:
        """Kirim HEARTBEAT tanpa menunggu; lewati bila lock kirim sedang dipakai.

        Heartbeat boleh hilang satu-dua kali, data hasil tidak boleh tertahan di belakang
        kiriman 4 MiB (ADR-021). Master tetap melihat Worker hidup dari pesan lain.
        """
        sock = self._sock
        if sock is None:
            raise ConnectionError("socket Worker belum terhubung")
        if not self._send_lock.acquire(blocking=False):
            return
        try:
            send_msg(sock, header)
        finally:
            self._send_lock.release()

    # -- utama -----------------------------------------------------------
    def run(self) -> int:
        """Jalankan Worker sampai SHUTDOWN, ERROR, atau koneksi putus."""
        host, port = parse_master_address(self.config.master)
        try:
            self._sock = connect_with_retry(host, port)
        except ConnectionError as exc:
            print(f"WORKER GAGAL: {exc}", file=sys.stderr)
            return constants.EXIT_ERROR
        sock = self._sock
        tune_socket(sock)
        sock.settimeout(constants.DEFAULT_SOCKET_TIMEOUT)

        results: queue.Queue[TaskResult] = queue.Queue()
        executor: Executor | None = None
        heartbeat: HeartbeatSender | None = None
        sender: threading.Thread | None = None
        code = constants.EXIT_OK
        try:
            self.send_frame(
                build_register_header(
                    self.config.worker_id,
                    hostname=self.hostname,
                    procs=self.config.procs,
                    version=self.protocol_version,
                )
            )
            ack = recv_msg(sock)
            msg_type = validate_message(ack.header)
            if msg_type is MessageType.ERROR:
                # Master menolak sebelum REGISTER_ACK (mis. SERVER_FULL saat Worker
                # berlebih pada E6): tampilkan kode agar operator tahu penyebabnya.
                print(
                    f"WORKER DITOLAK {ack.header['code']}: {ack.header['message']}",
                    file=sys.stderr,
                )
                return constants.EXIT_ERROR
            if msg_type is not MessageType.REGISTER_ACK:
                print(f"WORKER: balasan tak terduga {msg_type.value}", file=sys.stderr)
                return constants.EXIT_ERROR
            if not ack.header["accepted"]:
                return self._report_rejection(sock, str(ack.header["reason"]))

            interval = float(ack.header["heartbeat_interval"])
            # Master kini punya thread pengirim sendiri sehingga selalu membaca pesan;
            # batas ini hanya perlu menahan jeda jaringan biasa (ADR-021).
            sock.settimeout(self.config.socket_timeout)
            executor = Executor(
                self.config.procs,
                results.put,
                throttle=self.config.throttle,
                task_fail_rate=self.config.task_fail_rate,
                seed=self.config.seed,
            )
            heartbeat = HeartbeatSender(
                self.send_heartbeat,
                interval=interval,
                inflight=self.inflight_count,
                sampler=ProcessSampler().snapshot,
                clock=self.clock,
            )
            heartbeat.start()
            if self.config.fail_after_sec > 0:
                threading.Thread(
                    target=self._fail_after_seconds, name="fail-timer", daemon=True
                ).start()
            sender = threading.Thread(
                target=self._sender_loop, args=(results,), name="sender", daemon=True
            )
            sender.start()
            self.send_frame(make_header(MessageType.REQUEST, credits=self.config.procs))
            code = self._receive_loop(sock, executor)
        except ProtocolError as exc:
            self.exit_reason = f"protokol tidak valid: {exc}"
            print(f"WORKER: {self.exit_reason}", file=sys.stderr)
            code = constants.EXIT_ERROR
        except TimeoutError:
            self.exit_reason = "MASTER HILANG (tidak ada pesan dari Master)"
            print(f"WORKER: {self.exit_reason}", file=sys.stderr)
            code = constants.EXIT_ERROR
        except ConnectionError as exc:
            self.exit_reason = f"MASTER HILANG (koneksi terputus: {exc})"
            print(f"WORKER: {self.exit_reason}", file=sys.stderr)
            code = constants.EXIT_ERROR
        except OSError as exc:
            self.exit_reason = f"koneksi terputus: {exc}"
            print(f"WORKER: {self.exit_reason}", file=sys.stderr)
            code = constants.EXIT_ERROR
        finally:
            self._stop.set()
            if heartbeat is not None:
                heartbeat.stop()
            with contextlib.suppress(ConnectionError, OSError):
                self.send_frame(make_header(MessageType.BYE, worker_id=self.config.worker_id))
            if executor is not None:
                executor.close()
            if sender is not None:
                sender.join(timeout=5.0)
            close_quietly(sock)
            self._sock = None
            # Alasan keluar selalu tercatat di log Worker, bukan hanya di layar.
            if code == constants.EXIT_OK:
                logger.info("Worker %s selesai: %s", self.config.worker_id, "SHUTDOWN")
            else:
                logger.warning(
                    "Worker %s keluar (kode %s): %s",
                    self.config.worker_id,
                    code,
                    self.exit_reason or "tanpa alasan",
                )
        return code

    def _report_rejection(self, sock: socket.socket, reason: str) -> int:
        """Cetak alasan penolakan REGISTER beserta kode ERROR bila ada."""
        code_text = "DITOLAK"
        try:
            frame = recv_msg(sock)
            if frame.header.get("type") == "ERROR":
                code_text = str(frame.header.get("code"))
                print(
                    f"WORKER DITOLAK {code_text}: {frame.header.get('message')}",
                    file=sys.stderr,
                )
        except (ConnectionError, OSError, ProtocolError):
            pass
        if code_text == "DITOLAK":
            print(f"WORKER DITOLAK: {reason}", file=sys.stderr)
        return constants.EXIT_ERROR

    def _receive_loop(self, sock: socket.socket, executor: Executor) -> int:
        while True:
            frame = recv_msg(sock)
            msg_type = validate_message(frame.header)
            if msg_type is MessageType.TASK:
                task = Task(
                    task_id=int(frame.header["task_id"]),
                    file=str(frame.header["file"]),
                    index=int(frame.header["index"]),
                    offset=0,
                    length=int(frame.header["orig_size"]),
                )
                with self._inflight_lock:
                    self._inflight[task.task_id] = task
                executor.submit(
                    task,
                    frame.payload,
                    str(frame.header["algo"]),
                    int(frame.header["level"]),
                )
            elif msg_type is MessageType.HEARTBEAT_ACK:
                continue
            elif msg_type is MessageType.KILL:
                # Meniru SIGKILL: tidak ada BYE, tidak ada flush buffer hasil. Master
                # mencatat `worker_dead` saat socket putus sehingga lama deteksi terukur.
                print(
                    f"WORKER DIMATIKAN MASTER: {frame.header.get('reason', '')}",
                    file=sys.stderr,
                    flush=True,
                )
                os._exit(constants.EXIT_KILLED)
            elif msg_type is MessageType.SHUTDOWN:
                logger.info("SHUTDOWN diterima: %s", frame.header.get("reason"))
                return constants.EXIT_OK
            elif msg_type is MessageType.ERROR:
                print(
                    f"WORKER ERROR {frame.header['code']}: {frame.header['message']}",
                    file=sys.stderr,
                )
                return constants.EXIT_ERROR
            else:
                print(f"WORKER: pesan tidak diharapkan {msg_type.value}", file=sys.stderr)
                return constants.EXIT_ERROR

    def _after_result_sent(self) -> None:
        """Hitung hasil terkirim dan keluar paksa bila `fail_after_tasks` tercapai."""
        self._completed += 1
        limit = self.config.fail_after_tasks
        if limit > 0 and self._completed >= limit:
            os._exit(constants.EXIT_ERROR)

    def _fail_after_seconds(self) -> None:
        """Keluar paksa setelah `fail_after_sec` detik bila run belum selesai."""
        if not self._stop.wait(self.config.fail_after_sec):
            os._exit(constants.EXIT_ERROR)

    def _sender_loop(self, results: queue.Queue[TaskResult]) -> None:
        """Kirim RESULT dan minta satu credit baru untuk setiap task selesai."""
        while not self._stop.is_set() or not results.empty():
            try:
                result = results.get(timeout=0.05)
            except queue.Empty:
                continue
            with self._inflight_lock:
                task = self._inflight.pop(result.task_id, None)
            if task is None:
                continue
            try:
                started = time.monotonic()
                self.send_frame(build_result_header(task, result), result.data or b"")
                elapsed = time.monotonic() - started
                if elapsed >= constants.SLOW_SEND_WARN_SEC:
                    logger.warning(
                        "kirim RESULT task %s lambat: %.1f dtk (%d byte)",
                        task.task_id,
                        elapsed,
                        len(result.data or b""),
                    )
                self.send_frame(make_header(MessageType.REQUEST, credits=1))
            except (ConnectionError, OSError):
                self._stop.set()
                return
            self._after_result_sent()
