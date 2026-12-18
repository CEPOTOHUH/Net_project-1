#!/usr/bin/env python3
"""Клиент «UDP Ping» — лабораторная работа №5, вариант 6.

Клиент отправляет серверу ``count`` эхо-запросов по UDP, ожидает ответ на
каждый запрос не дольше ``timeout`` секунд и печатает ответ сервера и время
оборота (RTT). Если ответ не получен, выводится ``Request timed out``.

Формат запроса: ``PING <seq> <timestamp>`` (см. ``docs/protocol.md``).
Ответ сервера — та же строка, приведённая к верхнему регистру.

Запуск::

    python client/udp_ping_client.py [host] [--port PORT] [--count N] [--timeout SEC]

Зависимости: только стандартная библиотека Python 3.10+.
"""

from __future__ import annotations

import argparse
import socket
import sys
import time
from dataclasses import dataclass
from typing import Callable, Sequence

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 12000
DEFAULT_COUNT = 10
DEFAULT_TIMEOUT = 1.0
MAX_PACKET_SIZE = 2048


@dataclass(frozen=True)
class PingResult:
    """Результат одного эхо-запроса."""

    seq: int
    success: bool
    message: str | None = None
    rtt: float | None = None


def build_ping_message(seq: int, timestamp: float) -> bytes:
    """Сформировать эхо-запрос ``PING <seq> <timestamp>`` в кодировке ASCII."""
    return f"PING {seq} {timestamp:.6f}".encode("ascii")


def ping_once(
    sock: socket.socket,
    host: str,
    port: int,
    seq: int,
    timeout: float,
) -> PingResult:
    """Отправить один эхо-запрос и дождаться ответа именно на него.

    Ожидание ограничено тайм-аутом ``timeout`` секунд. Ответы с другим
    номером запроса (запоздавшие или чужие) игнорируются, пока не истечёт
    тайм-аут.
    """
    payload = build_ping_message(seq, time.time())
    start = time.perf_counter()

    sock.sendto(payload, (host, port))

    deadline = start + timeout
    while True:
        remaining = deadline - time.perf_counter()
        if remaining <= 0:
            return PingResult(seq=seq, success=False)

        sock.settimeout(remaining)
        try:
            data, _address = sock.recvfrom(MAX_PACKET_SIZE)
        except (socket.timeout, TimeoutError, ConnectionResetError):
            # Тайм-аут или ICMP «порт недоступен» (Windows) — пакет потерян.
            return PingResult(seq=seq, success=False)

        rtt = time.perf_counter() - start
        message = data.decode("ascii", errors="replace").strip()
        if message.startswith(f"PING {seq} ") or message == f"PING {seq}":
            return PingResult(seq=seq, success=True, message=message, rtt=rtt)
        # Ответ относится к другому запросу — ждём дальше до тайм-аута.


def format_result(result: PingResult) -> str:
    """Строка вывода для одного запроса."""
    if result.success and result.rtt is not None:
        return f"PING {result.seq}: reply {result.message}, RTT = {result.rtt:.4f} s"
    return f"PING {result.seq}: Request timed out"


def format_statistics(results: Sequence[PingResult]) -> str:
    """Итоговая статистика по всем запросам."""
    sent = len(results)
    rtts = [r.rtt for r in results if r.success and r.rtt is not None]
    received = len(rtts)
    lost = sent - received
    loss_percent = (lost / sent * 100.0) if sent else 0.0

    lines = [
        "--- Statistics ---",
        f"Packets: sent = {sent}, received = {received}, lost = {lost} "
        f"({loss_percent:.1f}% loss)",
    ]
    if rtts:
        lines.append(
            f"RTT (s): min = {min(rtts):.4f}, avg = {sum(rtts) / len(rtts):.4f}, "
            f"max = {max(rtts):.4f}"
        )
    else:
        lines.append("RTT (s): no replies")
    return "\n".join(lines)


def run_pings(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    count: int = DEFAULT_COUNT,
    timeout: float = DEFAULT_TIMEOUT,
    output: Callable[[str], None] = print,
) -> list[PingResult]:
    """Отправить ``count`` запросов и вернуть список результатов."""
    results: list[PingResult] = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        for seq in range(1, count + 1):
            result = ping_once(sock, host, port, seq, timeout)
            results.append(result)
            output(format_result(result))
    output(format_statistics(results))
    return results


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="UDP Ping client (lab 5, variant 6): sends echo requests "
        "and prints replies with RTT."
    )
    parser.add_argument(
        "host",
        nargs="?",
        default=DEFAULT_HOST,
        help=f"server IP address or hostname (default: {DEFAULT_HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"server UDP port (default: {DEFAULT_PORT})",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help=f"number of echo requests (default: {DEFAULT_COUNT})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"reply timeout in seconds (default: {DEFAULT_TIMEOUT})",
    )

    args = parser.parse_args(argv)
    if args.count <= 0:
        parser.error("--count must be a positive integer")
    if args.timeout <= 0:
        parser.error("--timeout must be a positive number")
    if not 1 <= args.port <= 65535:
        parser.error("--port must be in range 1..65535")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    print(
        f"Pinging {args.host} via UDP on port {args.port}: "
        f"{args.count} requests, timeout {args.timeout:g} s"
    )
    try:
        run_pings(args.host, args.port, args.count, args.timeout)
    except OSError as exc:
        print(
            f"Error: cannot send UDP packets to {args.host}:{args.port}: {exc}",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
