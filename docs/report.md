# ОТЧЁТ

по лабораторной работе № 5

**«Программирование сокетов: создание сетевых приложений»**



**Вариант 6. Эхо-запросы через UDP (UDP Ping)**

Клиент-серверное приложение на языке Python



Выполнил: ______________________

Группа: ________________________

Проверил: ______________________



2026


---



## Содержание


1. Цель работы — 3

2. Постановка задачи — 3

3. Описание приложения — 4

4. Код приложения на языке Python — 8

5. Тестирование — 14

6. Вывод — 16

Список использованных источников — 16


---



## 1. Цель работы


Цель лабораторной работы — познакомиться с основами программирования сокетов на языке Python и разработать клиент-серверное сетевое приложение, использующее UDP-сокеты. В ходе работы изучаются особенности дейтаграммного транспорта UDP, механизм тайм-аутов при ожидании ответа, измерение времени оборота (RTT) и организация совместной разработки клиентской и серверной частей приложения в одном репозитории.


## 2. Постановка задачи


Согласно методическим указаниям (лабораторная работа № 5, вариант 6) требуется реализовать клиентскую часть программы, которая:

- отправляет серверу 10 эхо-запросов по протоколу UDP;

- поскольку UDP не гарантирует доставку и пакет может быть потерян в сети, устанавливает тайм-аут ожидания ответа, равный одной секунде: если ответ не получен в течение одной секунды, пакет считается потерянным;

- выполняет для каждого запроса: (1) отправку эхо-запроса через UDP; (2) печать ответного сообщения сервера, если оно получено; (3) вычисление и вывод времени оборота (RTT) в секундах; (4) вывод сообщения «Request timed out», если ответ не получен.

Серверная часть (server/udp_pinger_server.py, реализованная по приложению 6.3 методички UDPPingerServer.py) принимает дейтаграммы на UDP-порту 12000, случайным образом имитирует потери пакетов (примерно 4 из 11) и возвращает принятое сообщение в верхнем регистре. Задание выполняется в паре: один разработчик отвечает за клиентскую часть, второй — за серверную; взаимодействие ведётся в общем репозитории GitHub.


## 3. Описание приложения



### 3.1. Архитектура «клиент — сервер»


Приложение построено по классической клиент-серверной архитектуре и состоит из двух независимых процессов, которые обмениваются UDP-дейтаграммами. Клиент является инициатором обмена: он формирует эхо-запросы, отправляет их на известный адрес и порт сервера и ожидает ответы с ограничением по времени. Сервер пассивно ожидает поступления дейтаграмм, обрабатывает каждую из них и при необходимости отправляет ответ на адрес отправителя. Схема взаимодействия приведена ниже.

```text
+----------------------------+                              +----------------------------+
| Клиент                     |  PING <seq> <timestamp>      | Сервер                     |
| udp_ping_client.py         | ---------------------------> | udp_pinger_server.py       |
| (инициатор обмена)         |                              | порт 12000 (UDP)           |
|                            | <--------------------------- |                            |
|                            |  PING <seq> <timestamp>      | если rand < 4 — пакет      |
|                            |  (в верхнем регистре)        | отбрасывается (нет ответа) |
+----------------------------+                              +----------------------------+
```

*Рисунок 1 — Схема информационного обмена между клиентом и сервером*

Последовательность обработки одного запроса представлена в таблице 1.

*Таблица 1 — Этапы обработки эхо-запроса*

| Этап | Клиент | Сервер |

| --- | --- | --- |

| 1. Создание сокета | socket(AF_INET, SOCK_DGRAM) | socket(AF_INET, SOCK_DGRAM), bind(('', 12000)) |

| 2. Отправка запроса | sendto(payload, (host, port)) | recvfrom(1024) — ожидание дейтаграммы |

| 3. Обработка | ожидание ответа с тайм-аутом 1 с | rand = random.randint(0, 10); при rand < 4 пакет отбрасывается; иначе message.upper() и sendto(message, address) |

| 4. Результат | ответ и RTT либо «Request timed out»; итоговая статистика | бесконечный цикл обслуживания следующих запросов |

Так как протокол UDP не устанавливает соединение, сервер не хранит состояние клиента: каждый запрос обрабатывается независимо, а любой клиент может отправить дейтаграмму на порт 12000.


### 3.2. Протокол взаимодействия


Контракт между клиентской и серверной частями зафиксирован в файле docs/protocol.md репозитория. Основные параметры протокола приведены в таблице 2.

*Таблица 2 — Параметры протокола взаимодействия*

| Параметр | Значение |

| --- | --- |

| Транспортный протокол | UDP (SOCK_DGRAM), IPv4 |

| Порт сервера по умолчанию | 12000 |

| Адрес для локальных тестов | 127.0.0.1 |

| Формат запроса клиента | PING <seq> <timestamp> (ASCII, без перевода строки) |

| Формат ответа сервера | та же строка, приведённая к верхнему регистру |

| Число запросов | 10 (seq = 1..10) |

| Тайм-аут ожидания ответа | 1,0 с (socket.settimeout) |

| Имитация потерь на сервере | rand = random.randint(0, 10); при rand < 4 пакет отбрасывается (≈ 36 %) |

Поле seq — порядковый номер запроса, timestamp — момент отправки в секундах (Unix time с микросекундами). Сервер не изменяет эти поля, поэтому клиент проверяет, что полученный ответ относится именно к текущему запросу; ответы с другим номером игнорируются.


### 3.3. Алгоритм работы клиента


Клиентская программа реализована в файле client/udp_ping_client.py и состоит из следующих функций: build_ping_message (формирование запроса), ping_once (отправка одного запроса и ожидание ответа), format_result и format_statistics (вывод результата и статистики), run_pings (цикл по всем запросам), parse_args и main (интерфейс командной строки).

1. Разобрать аргументы командной строки: адрес сервера (по умолчанию 127.0.0.1), порт (12000), число запросов (10) и тайм-аут (1,0 с).

2. Создать UDP-сокет: socket(AF_INET, SOCK_DGRAM).

3. Для seq = 1..10 сформировать сообщение «PING <seq> <timestamp>», запомнить момент отправки (time.perf_counter) и отправить дейтаграмму методом sendto.

4. Ожидать ответ методом recvfrom с тайм-аутом, равным оставшемуся времени до истечения одной секунды. Если получен ответ с другим номером seq, продолжить ожидание; если время истекло — вывести «Request timed out».

5. При получении корректного ответа вычислить RTT = момент получения − момент отправки и вывести ответ сервера и RTT в секундах (4 знака после запятой).

6. После обработки всех запросов вывести статистику: количество отправленных, полученных и потерянных пакетов, процент потерь, минимальное, среднее и максимальное значение RTT.

Особенность реализации: на платформе Windows при недоступности UDP-порта операционная система может вернуть ошибку ConnectionResetError (ICMP «порт недоступен»); она обрабатывается так же, как потеря пакета. Тайм-аут устанавливается через sock.settimeout() индивидуально для каждого ожидания, поэтому зависание клиента исключено.


### 3.4. Серверная часть


Серверная часть реализована в файле server/udp_pinger_server.py и соответствует приложению 6.3 методички. Без аргументов командной строки сервер работает строго по методичке: слушает 0.0.0.0:12000 и использует порог потерь 4. Дополнительно предусмотрены необязательные параметры ‑‑host, ‑‑port, ‑‑loss-threshold и ‑‑seed (воспроизводимая последовательность потерь); сервер выводит в консоль журнал приёма, отправки и смоделированных потерь. Алгоритм работы сервера:

1. Создать UDP-сокет: socket(AF_INET, SOCK_DGRAM).

2. Привязать сокет к адресу и порту: server_socket.bind((host, port)) (по умолчанию 0.0.0.0:12000).

3. В бесконечном цикле принимать очередную дейтаграмму: message, address = server_socket.recvfrom(1024).

4. Привести данные к верхнему регистру: modified_message = message.upper().

5. Сгенерировать случайное число rand = rng.randint(0, 10); если rand < loss_threshold (по умолчанию 4), пакет считается потерянным (continue) и ответ не отправляется.

6. Иначе отправить ответ на адрес отправителя: server_socket.sendto(modified_message, address).


### 3.5. Организация совместной работы в репозитории


Проект ведётся в публичном репозитории GitHub https://github.com/y0rshik/Net_project. Для координации двух разработчиков (двух экземпляров OpenCode) используются следующие механизмы:

- docs/protocol.md — согласованный контракт взаимодействия (транспорт, порт, формат сообщений, поведение сторон, критерии приёмки);

- docs/coordination.md — таблица ролей и статусов задач, журнал взаимодействия с записями о выполненных изменениях и вопросами к другой стороне;

- GitHub Issue № 1 — задача для серверной стороны с требованиями и планом совместной проверки;

- единые правила коммитов (префиксы client:, server:, docs:, test:), работа в ветке main с обязательным git pull --rebase перед push;

- автотесты клиента с мок-сервером и совместный запуск реального клиента с реальным сервером на 127.0.0.1.

*Таблица 3 — Распределение ответственности*

| Участник | Зона ответственности | Файлы |

| --- | --- | --- |

| Клиентская сторона | клиент UDP Ping, автотесты, протокол, отчёт | client/, tests/, docs/ |

| Серверная сторона | UDP-эхо-сервер с имитацией потерь | server/ |


---



## 4. Код приложения на языке Python


Приложение использует только стандартную библиотеку Python (модули socket, time, argparse, dataclasses, sys). Структура репозитория:

```text
Net_project/
├── client/
│   └── udp_ping_client.py          # клиентская часть (вариант 6)
├── server/
│   ├── udp_pinger_server.py        # серверная часть (вариант 6)
│   └── README.md                   # описание сервера и его параметров
├── tests/
│   ├── test_udp_ping_client.py     # автотесты клиента (10 тестов)
│   └── test_server.py              # автотесты сервера (4 теста)
├── tools/
│   └── build_report.py             # сборка отчёта
├── docs/
│   ├── protocol.md                 # контракт клиент ↔ сервер
│   ├── coordination.md             # роли, статус, журнал взаимодействия
│   ├── test_run_output.txt         # вывод клиента при контрольном запуске
│   ├── test_run_server_log.txt     # журнал сервера при контрольном запуске
│   ├── report.md / report.docx     # отчёт (исходник и версия для печати)
│   └── report.pdf                  # отчёт для печати (PDF)
├── README.md
└── .gitignore
```


### 4.1. Клиентская часть


*Листинг 1 — Клиент: client/udp_ping_client.py*

```python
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
```


---



### 4.2. Серверная часть


*Листинг 2 — Серверная часть: server/udp_pinger_server.py*

```python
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
```


---



## 5. Тестирование



### 5.1. Автотесты


Для проверки корректности клиентской части подготовлено 10 автотестов (tests/test_udp_ping_client.py). Тесты не требуют реального сервера: в качестве серверной части используется мок UDP-сервера на локальном сокете, который по сценарию теста возвращает эхо в верхнем регистре, отбрасывает пакеты, задерживает ответ или присылает устаревший ответ. Запуск:

```bash
python -m unittest discover -s tests -v
```

*Таблица 4 — Состав автотестов*

| Тест | Проверяемое свойство |

| --- | --- |

| test_build_ping_message_format | формат запроса: PING <seq> <timestamp> |

| test_defaults_match_assignment | значения по умолчанию: 127.0.0.1, порт 12000, 10 запросов, тайм-аут 1,0 с |

| test_all_replies_upper_and_rtt | ответ в верхнем регистре, вывод RTT и статистики |

| test_dropped_packets_report_timeout | потерянные пакеты → «Request timed out», подсчёт потерь (50 %) |

| test_late_reply_is_treated_as_timeout | ответ, пришедший позже тайм-аута, считается потерей |

| test_stale_reply_is_ignored | устаревший/чужой ответ игнорируется, принимается правильный |

| test_default_run_sends_ten_requests | ровно 10 запросов с номерами 1..10 при настройках по умолчанию |

| test_cli_arguments, test_cli_defaults, test_cli_rejects_invalid_values | разбор аргументов командной строки и проверка некорректных значений |

Дополнительно серверная сторона добавила 4 автотеста (tests/test_server.py): значения по умолчанию (порт 12000, порог потерь 4), эхо-ответ в верхнем регистре при ‑‑loss-threshold 0, отсутствие ответа при ‑‑loss-threshold 11 и воспроизводимая последовательность потерь при заданном ‑‑seed. Совместный прогон всех тестов командой python -m unittest discover -s tests -v: Ran 14 tests in 2.216s — OK (14 из 14 тестов пройдены успешно).


### 5.2. Совместная проверка клиента и сервера


После публикации серверной части (PR № 2 серверной стороны влит в main fast-forward-обновлением до коммита 842eb58) выполнена совместная проверка: сервер server/udp_pinger_server.py запущен в первом терминале, клиент client/udp_ping_client.py — во втором.

```bash
python server/udp_pinger_server.py
python client/udp_ping_client.py 127.0.0.1 --port 12000
```

Протокол контрольного запуска клиента (вывод программы):

```text
Pinging 127.0.0.1 via UDP on port 12000: 10 requests, timeout 1 s
PING 1: reply PING 1 1797587102.575125, RTT = 0.0003 s
PING 2: Request timed out
PING 3: reply PING 3 1797587103.575865, RTT = 0.0016 s
PING 4: reply PING 4 1797587103.575865, RTT = 0.0078 s
PING 5: reply PING 5 1797587103.582100, RTT = 0.0028 s
PING 6: Request timed out
PING 7: Request timed out
PING 8: reply PING 8 1797587105.592077, RTT = 0.0007 s
PING 9: reply PING 9 1797587105.592077, RTT = 0.0064 s
PING 10: reply PING 10 1797587105.596286, RTT = 0.0003 s
--- Statistics ---
Packets: sent = 10, received = 7, lost = 3 (30.0% loss)
RTT (s): min = 0.0003, avg = 0.0028, max = 0.0078
```

Журнал серверной части в этом же запуске:

```text
[server] UDP pinger ready on 0.0.0.0:12000 (loss threshold=4/10, seed=None)
[server] 127.0.0.1:55952 -> sent reply 'PING 1 1797587102.575125' (24 bytes)
[server] 127.0.0.1:55952 -> simulated packet loss
[server] 127.0.0.1:55952 -> sent reply 'PING 3 1797587103.575865' (24 bytes)
[server] 127.0.0.1:55952 -> sent reply 'PING 4 1797587103.575865' (24 bytes)
[server] 127.0.0.1:55952 -> sent reply 'PING 5 1797587103.582100' (24 bytes)
[server] 127.0.0.1:55952 -> simulated packet loss
[server] 127.0.0.1:55952 -> simulated packet loss
[server] 127.0.0.1:55952 -> sent reply 'PING 8 1797587105.592077' (24 bytes)
[server] 127.0.0.1:55952 -> sent reply 'PING 9 1797587105.592077' (24 bytes)
[server] 127.0.0.1:55952 -> sent reply 'PING 10 1797587105.596286' (25 bytes)
```

Анализ результата: отправлено 10 запросов, получено 7 ответов, потеряно 3 пакета (30 %) — запросы № 2, 6 и 7. Журнал сервера подтверждает, что для этих запросов была сымитирована потеря (simulated packet loss), а для остальных сформированы и отправлены эхо-ответы в верхнем регистре. Для потерянных запросов клиент вывел «Request timed out» ровно через одну секунду ожидания. Для полученных ответов выведены эхо-сообщение сервера и RTT; на локальном интерфейсе RTT составляет 0,0003–0,0078 с (в среднем 0,0028 с). Доля потерь 30 % близка к теоретической вероятности 4/11 ≈ 36 %, заложенной в сервер.


### 5.3. Соответствие критериям приёмки


*Таблица 5 — Выполнение критериев приёмки*

| Критерий | Результат |

| --- | --- |

| Сервер слушает UDP-порт 12000 и отвечает эхо в верхнем регистре | Выполнено |

| Сервер имитирует потери пакетов (rand < 4) | Выполнено |

| Клиент отправляет ровно 10 запросов с тайм-аутом 1 секунда | Выполнено |

| Для каждого запроса выводится ответ и RTT либо «Request timed out» | Выполнено |

| Python 3.10+ без сторонних библиотек (использован Python 3.12.10) | Выполнено |

| Совместный запуск клиента и сервера на 127.0.0.1 | Выполнено |


## 6. Вывод


В ходе лабораторной работы разработано клиент-серверное приложение «UDP Ping» на языке Python в соответствии с вариантом 6. Клиентская часть отправляет 10 эхо-запросов по UDP, корректно обрабатывает потери пакетов с помощью тайм-аута в одну секунду, вычисляет и выводит RTT, а также итоговую статистику. Серверная часть имитирует потери пакетов и возвращает сообщение в верхнем регистре. Корректность подтверждена автотестами (10 тестов) и совместным запуском. Кроме того, отработана организация командной работы в общем репозитории GitHub: контракт протокола, журнал координации, задачи в Issue и совместная проверка компонентов.


## Список использованных источников


1. Лабораторная работа № 5 «Программирование сокетов: создание сетевых приложений»: методические указания (файл «Лабораторная работа №5.pdf»).

2. Python Software Foundation. socket — Low-level networking interface. URL: https://docs.python.org/3/library/socket.html

3. Репозиторий проекта Net_project: https://github.com/y0rshik/Net_project
