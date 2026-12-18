#!/usr/bin/env python3
"""Автономные тесты серверной части (без клиентской части).

Запуск:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import random
import select
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER_SCRIPT = ROOT / "server" / "udp_pinger_server.py"
sys.path.insert(0, str(ROOT / "server"))
import udp_pinger_server as server_module  # noqa: E402


def reserve_udp_port() -> int:
    """Возвращает свободный UDP-порт на loopback-интерфейсе."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class ServerProcess:
    """Запускает сервер отдельным процессом и ждёт строку готовности."""

    def __init__(self, *extra_args: str) -> None:
        self.port = reserve_udp_port()
        self.proc = subprocess.Popen(
            [
                sys.executable,
                str(SERVER_SCRIPT),
                "--host",
                "127.0.0.1",
                "--port",
                str(self.port),
                *extra_args,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert self.proc.stdout is not None
        self.first_line = self.proc.stdout.readline()
        if "ready" not in self.first_line:
            self.close()
            raise RuntimeError(f"Сервер не запустился: {self.first_line!r}")

    def close(self) -> None:
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=3)
        if self.proc.stdout is not None:
            self.proc.stdout.close()

    def __enter__(self) -> "ServerProcess":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()


class ServerTests(unittest.TestCase):
    def test_default_port_and_loss_threshold(self) -> None:
        """Порт 12000 и порог потерь 4 соответствуют методичке."""
        self.assertEqual(server_module.DEFAULT_PORT, 12000)
        self.assertEqual(server_module.LOSS_THRESHOLD, 4)
        args = server_module.parse_args([])
        self.assertEqual(args.host, "0.0.0.0")
        self.assertEqual(args.port, 12000)
        self.assertEqual(args.loss_threshold, 4)

    def test_echo_returns_uppercase(self) -> None:
        """При loss-threshold=0 сервер отвечает и переводит текст в верхний регистр."""
        with ServerProcess("--loss-threshold", "0", "--seed", "1") as server:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.settimeout(1.0)
                for index in range(1, 4):
                    payload = f"Ping {index} 1700000000.{index}".encode()
                    client.sendto(payload, ("127.0.0.1", server.port))
                    reply, address = client.recvfrom(2048)
                    self.assertEqual(reply, payload.upper())
                    self.assertEqual(address, ("127.0.0.1", server.port))

    def test_loss_threshold_11_always_silent(self) -> None:
        """При loss-threshold=11 сервер не отвечает (имитация потери)."""
        with ServerProcess("--loss-threshold", "11", "--seed", "1") as server:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.settimeout(0.3)
                client.sendto(b"Ping 1 test", ("127.0.0.1", server.port))
                with self.assertRaises(socket.timeout):
                    client.recvfrom(2048)

    def test_seeded_loss_matches_randint_sequence(self) -> None:
        """С seed=123 последовательность потерь воспроизводима (randint(0,10) < 4)."""
        seed = 123
        total = 40
        rng = random.Random(seed)
        expected_lost = sum(1 for _ in range(total) if rng.randint(0, 10) < 4)
        expected_replies = total - expected_lost

        with ServerProcess("--seed", str(seed)) as server:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                for index in range(total):
                    client.sendto(f"Ping {index}".encode(), ("127.0.0.1", server.port))
                replies = 0
                deadline = time.monotonic() + 1.0
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        break
                    ready, _, _ = select.select([client], [], [], remaining)
                    if not ready:
                        break
                    client.recvfrom(2048)
                    replies += 1
                self.assertEqual(replies, expected_replies)


if __name__ == "__main__":
    unittest.main(verbosity=2)
