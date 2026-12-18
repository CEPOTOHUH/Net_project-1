"""Автотесты клиента UDP Ping (лабораторная работа №5, вариант 6).

Тесты не требуют реального сервера: в качестве серверной части используется
мини-сервер на локальном UDP-сокете, который отвечает по сценарию теста
(эхо в верхнем регистре, потеря пакетов, задержка, устаревший ответ).

Запуск::

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import contextlib
import io
import pathlib
import socket
import sys
import threading
import unittest

CLIENT_DIR = pathlib.Path(__file__).resolve().parents[1] / "client"
if str(CLIENT_DIR) not in sys.path:
    sys.path.insert(0, str(CLIENT_DIR))

import udp_ping_client as client  # noqa: E402


class MockUdpServer:
    """Мини-UDP-сервер для тестов.

    ``handler(data, addr)`` возвращает список действий:

    * ``bytes`` — отправить ответ немедленно;
    * ``(delay_seconds, bytes)`` — отправить ответ с задержкой;
    * пустой список — не отвечать (имитация потери).
    """

    def __init__(self, handler):
        self._handler = handler
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.settimeout(0.05)
        self.host, self.port = self._sock.getsockname()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._timers: list[threading.Timer] = []

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *_exc):
        self._stop.set()
        self._thread.join(timeout=2)
        for timer in self._timers:
            timer.cancel()
        try:
            self._sock.close()
        except OSError:
            pass

    def _send_later(self, delay: float, payload: bytes, addr) -> None:
        def send() -> None:
            if self._stop.is_set():
                return
            try:
                self._sock.sendto(payload, addr)
            except OSError:
                pass

        timer = threading.Timer(delay, send)
        timer.daemon = True
        timer.start()
        self._timers.append(timer)

    def _serve(self) -> None:
        while not self._stop.is_set():
            try:
                data, addr = self._sock.recvfrom(2048)
            except socket.timeout:
                continue
            except OSError:
                break
            for action in self._handler(data, addr) or []:
                if isinstance(action, tuple):
                    delay, payload = action
                    self._send_later(delay, payload, addr)
                else:
                    try:
                        self._sock.sendto(action, addr)
                    except OSError:
                        pass


def seq_of(data: bytes) -> int:
    return int(data.split()[1])


def echo_upper(data: bytes, _addr) -> list[bytes]:
    return [data.upper()]


class PingClientTests(unittest.TestCase):
    def test_build_ping_message_format(self):
        message = client.build_ping_message(3, 1766054321.5)
        self.assertEqual(message, b"PING 3 1766054321.500000")

    def test_defaults_match_assignment(self):
        self.assertEqual(client.DEFAULT_HOST, "127.0.0.1")
        self.assertEqual(client.DEFAULT_PORT, 12000)
        self.assertEqual(client.DEFAULT_COUNT, 10)
        self.assertEqual(client.DEFAULT_TIMEOUT, 1.0)

    def test_all_replies_upper_and_rtt(self):
        with MockUdpServer(echo_upper) as server:
            lines: list[str] = []
            results = client.run_pings(
                server.host, server.port, count=3, timeout=0.5, output=lines.append
            )

        self.assertEqual(len(results), 3)
        self.assertTrue(all(result.success for result in results))
        self.assertEqual([result.seq for result in results], [1, 2, 3])
        self.assertTrue(results[0].message.startswith("PING 1 "))
        self.assertGreaterEqual(results[0].rtt, 0.0)
        self.assertIn("RTT =", lines[0])
        self.assertIn("sent = 3, received = 3, lost = 0", lines[-1])

    def test_dropped_packets_report_timeout(self):
        def handler(data, _addr):
            return [] if seq_of(data) % 2 == 0 else [data.upper()]

        with MockUdpServer(handler) as server:
            lines: list[str] = []
            results = client.run_pings(
                server.host, server.port, count=4, timeout=0.15, output=lines.append
            )

        self.assertEqual([r.success for r in results], [True, False, True, False])
        self.assertEqual(sum("Request timed out" in line for line in lines), 2)
        self.assertIn(
            "Packets: sent = 4, received = 2, lost = 2 (50.0% loss)", lines[-1]
        )

    def test_late_reply_is_treated_as_timeout(self):
        def handler(data, _addr):
            return [(0.3, data.upper())]

        with MockUdpServer(handler) as server:
            lines: list[str] = []
            results = client.run_pings(
                server.host, server.port, count=1, timeout=0.1, output=lines.append
            )

        self.assertFalse(results[0].success)
        self.assertIn("Request timed out", lines[0])

    def test_stale_reply_is_ignored(self):
        def handler(data, _addr):
            # Сначала чужой ответ, затем правильный через 0.05 с.
            return [b"PING 99 0.000000", (0.05, data.upper())]

        with MockUdpServer(handler) as server:
            results = client.run_pings(
                server.host, server.port, count=1, timeout=0.5, output=lambda _s: None
            )

        self.assertTrue(results[0].success)
        self.assertTrue(results[0].message.startswith("PING 1 "))
        self.assertGreaterEqual(results[0].rtt, 0.04)

    def test_default_run_sends_ten_requests(self):
        with MockUdpServer(echo_upper) as server:
            lines: list[str] = []
            results = client.run_pings(server.host, server.port, output=lines.append)

        self.assertEqual(len(results), 10)
        self.assertEqual([result.seq for result in results], list(range(1, 11)))
        self.assertTrue(all(result.success for result in results))
        self.assertIn("sent = 10, received = 10, lost = 0", lines[-1])

    def test_cli_arguments(self):
        args = client.parse_args(
            ["example.org", "--port", "12001", "--count", "3", "--timeout", "0.5"]
        )
        self.assertEqual(args.host, "example.org")
        self.assertEqual(args.port, 12001)
        self.assertEqual(args.count, 3)
        self.assertEqual(args.timeout, 0.5)

    def test_cli_defaults(self):
        args = client.parse_args([])
        self.assertEqual(args.host, "127.0.0.1")
        self.assertEqual(args.port, 12000)
        self.assertEqual(args.count, 10)
        self.assertEqual(args.timeout, 1.0)

    def test_cli_rejects_invalid_values(self):
        for argv in (["--count", "0"], ["--timeout", "0"], ["--port", "70000"]):
            with self.subTest(argv=argv):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit):
                        client.parse_args(argv)


if __name__ == "__main__":
    unittest.main()
