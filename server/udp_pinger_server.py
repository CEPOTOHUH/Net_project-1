#!/usr/bin/env python3
"""Серверная часть приложения «UDP Pinger» (вариант 6, лабораторная работа №5).

Сервер принимает UDP-датаграммы, переводит текст в верхний регистр и
отправляет его обратно. Часть пакетов имитированно «теряется»: сервер не
отвечает на них, как если бы датаграмма потерялась в сети.

Запуск:
    python udp_pinger_server.py
    python udp_pinger_server.py --host 0.0.0.0 --port 12000
"""

from __future__ import annotations

import argparse
import random
import socket
import sys

DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 12000
BUFFER_SIZE = 1024
# Как в методичке: random.randint(0, 10) < 4. Из 11 равновероятных значений
# (0..10) потеря происходит при 0, 1, 2, 3, т.е. с вероятностью 4/11 ≈ 36,4 %.
LOSS_THRESHOLD = 4


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает параметры командной строки."""
    parser = argparse.ArgumentParser(
        description="UDP echo-сервер с имитацией потерь пакетов (вариант 6)."
    )
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help="IP-адрес для привязки сокета (по умолчанию 0.0.0.0 — все интерфейсы).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help="UDP-порт сервера (по умолчанию 12000).",
    )
    parser.add_argument(
        "--loss-threshold",
        type=int,
        default=LOSS_THRESHOLD,
        choices=range(0, 12),
        metavar="N",
        help=(
            "порог имитации потерь: пакет теряется, если randint(0, 10) < N "
            "(по умолчанию 4; N=0 — без потерь, N=11 — теряются все пакеты)."
        ),
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="зерно генератора случайных чисел для воспроизводимой имитации потерь.",
    )
    return parser.parse_args(argv)


def run_server(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    loss_threshold: int = LOSS_THRESHOLD,
    seed: int | None = None,
) -> None:
    """Запускает бесконечный цикл приёма и обработки UDP-датаграмм."""
    rng = random.Random(seed)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        server_socket.bind((host, port))
        print(
            f"[server] UDP pinger ready on {host}:{port} "
            f"(loss threshold={loss_threshold}/10, seed={seed})",
            flush=True,
        )

        while True:
            message, address = server_socket.recvfrom(BUFFER_SIZE)
            modified_message = message.upper()

            # Имитация потери пакета: при потере сервер не отправляет ответ.
            if rng.randint(0, 10) < loss_threshold:
                print(
                    f"[server] {address[0]}:{address[1]} -> simulated packet loss",
                    flush=True,
                )
                continue

            server_socket.sendto(modified_message, address)
            preview = modified_message.decode("utf-8", errors="replace")
            print(
                f"[server] {address[0]}:{address[1]} -> sent reply "
                f"{preview!r} ({len(modified_message)} bytes)",
                flush=True,
            )
    except KeyboardInterrupt:
        print("\n[server] stopped by user", flush=True)
    finally:
        server_socket.close()


def main(argv: list[str] | None = None) -> int:
    """Точка входа программы."""
    args = parse_args(argv)
    try:
        run_server(args.host, args.port, args.loss_threshold, args.seed)
    except OSError as exc:
        print(f"[server] socket error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
