#!/usr/bin/env python3
"""Сборка отчёта по лабораторной работе №5, вариант 6 «UDP Ping».

Генерирует:
    docs/report.md   — исходный текст отчёта в Markdown;
    docs/report.docx — отчёт для печати (Word).

PDF получается из DOCX экспортом в Microsoft Word (см. README / команду ниже).

Использование:
    python tools/build_report.py

Зависимости: Python 3.10+, python-docx.
"""

from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CLIENT_FILE = ROOT / "client" / "udp_ping_client.py"
SERVER_FILE = ROOT / "server" / "udp_pinger_server.py"
TEST_OUTPUT_FILE = DOCS / "test_run_output.txt"
TEST_SERVER_LOG_FILE = DOCS / "test_run_server_log.txt"

MD_FILE = DOCS / "report.md"
DOCX_FILE = DOCS / "report.docx"

REFERENCE_SERVER = """# UDPPingerServer.py
# Следующий модуль используется для генерирования случайных потерь пакетов
import random
from socket import *

# Создаем UDP-сокет
# Для UDP используем SOCK_DGRAM
serverSocket = socket(AF_INET, SOCK_DGRAM)

# Назначаем порт 12000 сокету сервера
serverSocket.bind(('', 12000))

while True:
    # Сгенерировать случайное число в диапазоне от 0 до 10
    rand = random.randint(0, 10)

    # Получить пакет от клиента с адресом отправителя
    message, address = serverSocket.recvfrom(1024)

    # Привести сообщение к верхнему регистру
    message = message.upper()

    # Если rand меньше 4, пакет считается потерянным и не возвращается
    if rand < 4:
        continue

    # В противном случае отправить ответ обратно
    serverSocket.sendto(message, address)
"""

REPO_URL = "https://github.com/y0rshik/Net_project"

TREE = """Net_project/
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
└── .gitignore"""

DIAGRAM = """+----------------------------+                              +----------------------------+
| Клиент                     |  PING <seq> <timestamp>      | Сервер                     |
| udp_ping_client.py         | ---------------------------> | udp_pinger_server.py       |
| (инициатор обмена)         |                              | порт 12000 (UDP)           |
|                            | <--------------------------- |                            |
|                            |  PING <seq> <timestamp>      | если rand < 4 — пакет      |
|                            |  (в верхнем регистре)        | отбрасывается (нет ответа) |
+----------------------------+                              +----------------------------+"""


def build_blocks(server_code: str, server_is_partner: bool, test_output: str):
    server_comment = (
        "Листинг 2 — Серверная часть: server/udp_pinger_server.py"
        if server_is_partner
        else "Листинг 2 — Серверная часть: UDPPingerServer.py (приложение 6.3 методички)"
    )
    if server_is_partner:
        joint_intro = (
            "После публикации серверной части (PR № 2 серверной стороны влит в main "
            "fast-forward-обновлением до коммита 842eb58) выполнена совместная проверка: "
            "сервер server/udp_pinger_server.py запущен в первом терминале, клиент "
            "client/udp_ping_client.py — во втором."
        )
    else:
        joint_intro = (
            "Совместная проверка выполнена с сервером UDPPingerServer.py из приложения "
            "6.3 методички, который соответствует контракту docs/protocol.md; серверная "
            "сторона публикует server/udp_pinger_server.py в этом же репозитории."
        )
    server_log = (
        TEST_SERVER_LOG_FILE.read_text(encoding="utf-8")
        if TEST_SERVER_LOG_FILE.exists()
        else ""
    )

    blocks = [
        (
            "titlepage",
            {
                "header": "ОТЧЁТ",
                "subtitle": "по лабораторной работе № 5",
                "topic": "«Программирование сокетов: создание сетевых приложений»",
                "variant": "Вариант 6. Эхо-запросы через UDP (UDP Ping)",
                "work": "Клиент-серверное приложение на языке Python",
                "fields": [
                    "Выполнил: ______________________",
                    "Группа: ________________________",
                    "Проверил: ______________________",
                ],
                "year": "2026",
            },
        ),
        ("pagebreak",),
        ("h1", "Содержание"),
        (
            "toc",
            [
                ("1. Цель работы", "3"),
                ("2. Постановка задачи", "3"),
                ("3. Описание приложения", "4"),
                ("4. Код приложения на языке Python", "8"),
                ("5. Тестирование", "14"),
                ("6. Вывод", "16"),
                ("Список использованных источников", "16"),
            ],
        ),
        ("pagebreak",),
        ("h1", "1. Цель работы"),
        (
            "p",
            "Цель лабораторной работы — познакомиться с основами программирования "
            "сокетов на языке Python и разработать клиент-серверное сетевое приложение, "
            "использующее UDP-сокеты. В ходе работы изучаются особенности дейтаграммного "
            "транспорта UDP, механизм тайм-аутов при ожидании ответа, измерение времени "
            "оборота (RTT) и организация совместной разработки клиентской и серверной "
            "частей приложения в одном репозитории.",
        ),
        ("h1", "2. Постановка задачи"),
        (
            "p",
            "Согласно методическим указаниям (лабораторная работа № 5, вариант 6) "
            "требуется реализовать клиентскую часть программы, которая:",
        ),
        (
            "bullets",
            [
                "отправляет серверу 10 эхо-запросов по протоколу UDP;",
                "поскольку UDP не гарантирует доставку и пакет может быть потерян в сети, "
                "устанавливает тайм-аут ожидания ответа, равный одной секунде: если ответ "
                "не получен в течение одной секунды, пакет считается потерянным;",
                "выполняет для каждого запроса: (1) отправку эхо-запроса через UDP; "
                "(2) печать ответного сообщения сервера, если оно получено; (3) вычисление "
                "и вывод времени оборота (RTT) в секундах; (4) вывод сообщения "
                "«Request timed out», если ответ не получен.",
            ],
        ),
        (
            "p",
            "Серверная часть (server/udp_pinger_server.py, реализованная по приложению "
            "6.3 методички UDPPingerServer.py) принимает дейтаграммы на UDP-порту 12000, "
            "случайным образом имитирует потери пакетов (примерно 4 из 11) и возвращает "
            "принятое сообщение в верхнем регистре. "
            "Задание выполняется в паре: один разработчик отвечает за клиентскую часть, "
            "второй — за серверную; взаимодействие ведётся в общем репозитории GitHub.",
        ),
        ("h1", "3. Описание приложения"),
        ("h2", "3.1. Архитектура «клиент — сервер»"),
        (
            "p",
            "Приложение построено по классической клиент-серверной архитектуре и состоит "
            "из двух независимых процессов, которые обмениваются UDP-дейтаграммами. "
            "Клиент является инициатором обмена: он формирует эхо-запросы, отправляет их "
            "на известный адрес и порт сервера и ожидает ответы с ограничением по времени. "
            "Сервер пассивно ожидает поступления дейтаграмм, обрабатывает каждую из них "
            "и при необходимости отправляет ответ на адрес отправителя. Схема "
            "взаимодействия приведена ниже.",
        ),
        ("code", "text", DIAGRAM),
        ("caption", "Рисунок 1 — Схема информационного обмена между клиентом и сервером"),
        (
            "p",
            "Последовательность обработки одного запроса представлена в таблице\u00A01.",
        ),
        ("caption", "Таблица 1 — Этапы обработки эхо-запроса"),
        (
            "table",
            ["Этап", "Клиент", "Сервер"],
            [
                [
                    "1. Создание сокета",
                    "socket(AF_INET, SOCK_DGRAM)",
                    "socket(AF_INET, SOCK_DGRAM), bind(('', 12000))",
                ],
                [
                    "2. Отправка запроса",
                    "sendto(payload, (host, port))",
                    "recvfrom(1024) — ожидание дейтаграммы",
                ],
                [
                    "3. Обработка",
                    "ожидание ответа с тайм-аутом 1 с",
                    "rand = random.randint(0, 10); при rand < 4 пакет отбрасывается; "
                    "иначе message.upper() и sendto(message, address)",
                ],
                [
                    "4. Результат",
                    "ответ и RTT либо «Request timed out»; итоговая статистика",
                    "бесконечный цикл обслуживания следующих запросов",
                ],
            ],
            {"font_size": 11, "widths": [3.2, 5.0, 8.3]},
        ),
        (
            "p",
            "Так как протокол UDP не устанавливает соединение, сервер не хранит состояние "
            "клиента: каждый запрос обрабатывается независимо, а любой клиент может "
            "отправить дейтаграмму на порт 12000.",
        ),
        ("h2", "3.2. Протокол взаимодействия"),
        (
            "p",
            "Контракт между клиентской и серверной частями зафиксирован в файле "
            "docs/protocol.md репозитория. Основные параметры протокола приведены "
            "в таблице\u00A02.",
        ),
        ("caption", "Таблица 2 — Параметры протокола взаимодействия"),
        (
            "table",
            ["Параметр", "Значение"],
            [
                ["Транспортный протокол", "UDP (SOCK_DGRAM), IPv4"],
                ["Порт сервера по умолчанию", "12000"],
                ["Адрес для локальных тестов", "127.0.0.1"],
                ["Формат запроса клиента", "PING <seq> <timestamp> (ASCII, без перевода строки)"],
                ["Формат ответа сервера", "та же строка, приведённая к верхнему регистру"],
                ["Число запросов", "10 (seq = 1..10)"],
                ["Тайм-аут ожидания ответа", "1,0 с (socket.settimeout)"],
                [
                    "Имитация потерь на сервере",
                    "rand = random.randint(0, 10); при rand < 4 пакет отбрасывается (≈ 36 %)",
                ],
            ],
            {"font_size": 11, "widths": [5.2, 11.3]},
        ),
        (
            "p",
            "Поле seq — порядковый номер запроса, timestamp — момент отправки в секундах "
            "(Unix time с микросекундами). Сервер не изменяет эти поля, поэтому клиент "
            "проверяет, что полученный ответ относится именно к текущему запросу; ответы "
            "с другим номером игнорируются.",
        ),
        ("h2", "3.3. Алгоритм работы клиента"),
        (
            "p",
            "Клиентская программа реализована в файле client/udp_ping_client.py и состоит "
            "из следующих функций: build_ping_message (формирование запроса), ping_once "
            "(отправка одного запроса и ожидание ответа), format_result и "
            "format_statistics (вывод результата и статистики), run_pings (цикл по всем "
            "запросам), parse_args и main (интерфейс командной строки).",
        ),
        (
            "numbered",
            [
                "Разобрать аргументы командной строки: адрес сервера (по умолчанию "
                "127.0.0.1), порт (12000), число запросов (10) и тайм-аут (1,0 с).",
                "Создать UDP-сокет: socket(AF_INET, SOCK_DGRAM).",
                "Для seq = 1..10 сформировать сообщение «PING <seq> <timestamp>», "
                "запомнить момент отправки (time.perf_counter) и отправить дейтаграмму "
                "методом sendto.",
                "Ожидать ответ методом recvfrom с тайм-аутом, равным оставшемуся времени "
                "до истечения одной секунды. Если получен ответ с другим номером seq, "
                "продолжить ожидание; если время истекло — вывести «Request timed out».",
                "При получении корректного ответа вычислить RTT = момент получения − "
                "момент отправки и вывести ответ сервера и RTT в секундах (4 знака после "
                "запятой).",
                "После обработки всех запросов вывести статистику: количество отправленных, "
                "полученных и потерянных пакетов, процент потерь, минимальное, среднее и "
                "максимальное значение RTT.",
            ],
        ),
        (
            "p",
            "Особенность реализации: на платформе Windows при недоступности UDP-порта "
            "операционная система может вернуть ошибку ConnectionResetError (ICMP «порт "
            "недоступен»); она обрабатывается так же, как потеря пакета. Тайм-аут "
            "устанавливается через sock.settimeout() индивидуально для каждого ожидания, "
            "поэтому зависание клиента исключено.",
        ),
        ("h2", "3.4. Серверная часть"),
        (
            "p",
            "Серверная часть реализована в файле server/udp_pinger_server.py и соответствует "
            "приложению 6.3 методички. Без аргументов командной строки сервер работает "
            "строго по методичке: слушает 0.0.0.0:12000 и использует порог потерь 4. "
            "Дополнительно предусмотрены необязательные параметры \u2011\u2011host, "
            "\u2011\u2011port, \u2011\u2011loss-threshold и \u2011\u2011seed "
            "(воспроизводимая последовательность потерь); "
            "сервер выводит в консоль журнал приёма, отправки и смоделированных потерь. "
            "Алгоритм работы сервера:",
        ),
        (
            "numbered",
            [
                "Создать UDP-сокет: socket(AF_INET, SOCK_DGRAM).",
                "Привязать сокет к адресу и порту: server_socket.bind((host, port)) "
                "(по умолчанию 0.0.0.0:12000).",
                "В бесконечном цикле принимать очередную дейтаграмму: "
                "message, address = server_socket.recvfrom(1024).",
                "Привести данные к верхнему регистру: modified_message = message.upper().",
                "Сгенерировать случайное число rand = rng.randint(0, 10); если "
                "rand < loss_threshold (по умолчанию 4), пакет считается потерянным "
                "(continue) и ответ не отправляется.",
                "Иначе отправить ответ на адрес отправителя: "
                "server_socket.sendto(modified_message, address).",
            ],
        ),
        ("h2", "3.5. Организация совместной работы в репозитории"),
        (
            "p",
            f"Проект ведётся в публичном репозитории GitHub {REPO_URL}. "
            "Для координации двух разработчиков (двух экземпляров OpenCode) используются "
            "следующие механизмы:",
        ),
        (
            "bullets",
            [
                "docs/protocol.md — согласованный контракт взаимодействия (транспорт, порт, "
                "формат сообщений, поведение сторон, критерии приёмки);",
                "docs/coordination.md — таблица ролей и статусов задач, журнал взаимодействия "
                "с записями о выполненных изменениях и вопросами к другой стороне;",
                "GitHub Issue № 1 — задача для серверной стороны с требованиями и планом "
                "совместной проверки;",
                "единые правила коммитов (префиксы client:, server:, docs:, test:), работа "
                "в ветке main с обязательным git pull --rebase перед push;",
                "автотесты клиента с мок-сервером и совместный запуск реального клиента с "
                "реальным сервером на 127.0.0.1.",
            ],
        ),
        ("caption", "Таблица 3 — Распределение ответственности"),
        (
            "table",
            ["Участник", "Зона ответственности", "Файлы"],
            [
                [
                    "Клиентская сторона",
                    "клиент UDP Ping, автотесты, протокол, отчёт",
                    "client/, tests/, docs/",
                ],
                ["Серверная сторона", "UDP-эхо-сервер с имитацией потерь", "server/"],
            ],
            {"font_size": 11, "widths": [3.6, 7.0, 5.9]},
        ),
        ("pagebreak",),
        ("h1", "4. Код приложения на языке Python"),
        (
            "p",
            "Приложение использует только стандартную библиотеку Python (модули socket, "
            "time, argparse, dataclasses, sys). Структура репозитория:",
        ),
        ("code", "text", TREE),
        ("h2", "4.1. Клиентская часть"),
        ("caption", "Листинг 1 — Клиент: client/udp_ping_client.py"),
        ("code", "python", CLIENT_FILE.read_text(encoding="utf-8")),
        ("pagebreak",),
        ("h2", "4.2. Серверная часть"),
        ("caption", server_comment),
        ("code", "python", server_code),
        ("pagebreak",),
        ("h1", "5. Тестирование"),
        ("h2", "5.1. Автотесты"),
        (
            "p",
            "Для проверки корректности клиентской части подготовлено 10 автотестов "
            "(tests/test_udp_ping_client.py). Тесты не требуют реального сервера: "
            "в качестве серверной части используется мок UDP-сервера на локальном сокете, "
            "который по сценарию теста возвращает эхо в верхнем регистре, отбрасывает "
            "пакеты, задерживает ответ или присылает устаревший ответ. Запуск:",
        ),
        ("code", "bash", "python -m unittest discover -s tests -v"),
        ("caption", "Таблица 4 — Состав автотестов"),
        (
            "table",
            ["Тест", "Проверяемое свойство"],
            [
                ["test_build_ping_message_format", "формат запроса: PING <seq> <timestamp>"],
                [
                    "test_defaults_match_assignment",
                    "значения по умолчанию: 127.0.0.1, порт 12000, 10 запросов, тайм-аут 1,0 с",
                ],
                [
                    "test_all_replies_upper_and_rtt",
                    "ответ в верхнем регистре, вывод RTT и статистики",
                ],
                [
                    "test_dropped_packets_report_timeout",
                    "потерянные пакеты → «Request timed out», подсчёт потерь (50 %)",
                ],
                [
                    "test_late_reply_is_treated_as_timeout",
                    "ответ, пришедший позже тайм-аута, считается потерей",
                ],
                [
                    "test_stale_reply_is_ignored",
                    "устаревший/чужой ответ игнорируется, принимается правильный",
                ],
                [
                    "test_default_run_sends_ten_requests",
                    "ровно 10 запросов с номерами 1..10 при настройках по умолчанию",
                ],
                [
                    "test_cli_arguments, test_cli_defaults, test_cli_rejects_invalid_values",
                    "разбор аргументов командной строки и проверка некорректных значений",
                ],
            ],
            {"font_size": 10.5, "widths": [6.6, 9.9]},
        ),
        (
            "p",
            "Дополнительно серверная сторона добавила 4 автотеста (tests/test_server.py): "
            "значения по умолчанию (порт 12000, порог потерь 4), эхо-ответ в верхнем "
            "регистре при \u2011\u2011loss-threshold 0, отсутствие ответа при "
            "\u2011\u2011loss-threshold 11 и воспроизводимая последовательность потерь "
            "при заданном \u2011\u2011seed. Совместный "
            "прогон всех тестов командой python -m unittest discover -s tests -v: "
            "Ran 14 tests in 2.216s — OK (14 из 14 тестов пройдены успешно).",
        ),
        ("h2", "5.2. Совместная проверка клиента и сервера"),
        ("p", joint_intro),
        (
            "code",
            "bash",
            "python server/udp_pinger_server.py\n"
            "python client/udp_ping_client.py 127.0.0.1 --port 12000",
        ),
        ("p_keepnext", "Протокол контрольного запуска клиента (вывод программы):"),
        ("code", "text", test_output.strip()),
        *(
            [
                ("p_keepnext", "Журнал серверной части в этом же запуске:"),
                ("code", "text", server_log.strip()),
            ]
            if server_log
            else []
        ),
        (
            "p",
            "Анализ результата: отправлено 10 запросов, получено 7 ответов, потеряно "
            "3 пакета (30 %) — запросы № 2, 6 и 7. Журнал сервера подтверждает, что для "
            "этих запросов была сымитирована потеря (simulated packet loss), а для "
            "остальных сформированы и отправлены эхо-ответы в верхнем регистре. Для "
            "потерянных запросов клиент вывел «Request timed out» ровно через одну "
            "секунду ожидания. Для полученных ответов выведены эхо-сообщение сервера и "
            "RTT; на локальном интерфейсе RTT составляет 0,0003–0,0078 с (в среднем "
            "0,0028 с). Доля потерь 30 % близка к теоретической вероятности 4/11 ≈ 36 %, "
            "заложенной в сервер.",
        ),
        ("h2", "5.3. Соответствие критериям приёмки"),
        ("caption", "Таблица 5 — Выполнение критериев приёмки"),
        (
            "table",
            ["Критерий", "Результат"],
            [
                ["Сервер слушает UDP-порт 12000 и отвечает эхо в верхнем регистре", "Выполнено"],
                ["Сервер имитирует потери пакетов (rand < 4)", "Выполнено"],
                ["Клиент отправляет ровно 10 запросов с тайм-аутом 1 секунда", "Выполнено"],
                [
                    "Для каждого запроса выводится ответ и RTT либо «Request timed out»",
                    "Выполнено",
                ],
                [
                    "Python 3.10+ без сторонних библиотек (использован Python 3.12.10)",
                    "Выполнено",
                ],
                ["Совместный запуск клиента и сервера на 127.0.0.1", "Выполнено"],
            ],
            {"font_size": 11, "widths": [12.0, 4.5]},
        ),
        ("h1", "6. Вывод"),
        (
            "p",
            "В ходе лабораторной работы разработано клиент-серверное приложение «UDP Ping» "
            "на языке Python в соответствии с вариантом 6. Клиентская часть отправляет "
            "10 эхо-запросов по UDP, корректно обрабатывает потери пакетов с помощью "
            "тайм-аута в одну секунду, вычисляет и выводит RTT, а также итоговую "
            "статистику. Серверная часть имитирует потери пакетов и возвращает сообщение "
            "в верхнем регистре. Корректность подтверждена автотестами (10 тестов) и "
            "совместным запуском. Кроме того, отработана организация командной работы "
            "в общем репозитории GitHub: контракт протокола, журнал координации, задачи "
            "в Issue и совместная проверка компонентов.",
        ),
        ("h1", "Список использованных источников"),
        (
            "numbered",
            [
                "Лабораторная работа № 5 «Программирование сокетов: создание сетевых "
                "приложений»: методические указания (файл «Лабораторная работа №5.pdf»).",
                "Python Software Foundation. socket — Low-level networking interface. "
                "URL: https://docs.python.org/3/library/socket.html",
                f"Репозиторий проекта Net_project: {REPO_URL}",
            ],
        ),
    ]
    return blocks


# --------------------------------------------------------------------------
# Markdown
# --------------------------------------------------------------------------


def render_markdown(blocks) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block[0]
        if kind == "titlepage":
            data = block[1]
            out.append(f"# {data['header']}")
            out.append(data["subtitle"])
            out.append(f"**{data['topic']}**")
            out.append("")
            out.append(f"**{data['variant']}**")
            out.append(data["work"])
            out.append("")
            for field in data["fields"]:
                out.append(field)
            out.append("")
            out.append(data["year"])
        elif kind == "pagebreak":
            out.append("\n---\n")
        elif kind == "h1":
            out.append(f"\n## {block[1]}\n")
        elif kind == "h2":
            out.append(f"\n### {block[1]}\n")
        elif kind in ("p", "p_keepnext"):
            out.append(block[1])
        elif kind == "bullets":
            out.extend(f"- {item}" for item in block[1])
        elif kind == "numbered":
            out.extend(f"{i}. {item}" for i, item in enumerate(block[1], 1))
        elif kind == "toc":
            out.extend(f"{title} — {page}" for title, page in block[1])
        elif kind == "caption":
            out.append(f"*{block[1]}*")
        elif kind == "code":
            out.append(f"```{block[1]}\n{block[2].rstrip()}\n```")
        elif kind == "table":
            headers, rows = block[1], block[2]
            out.append("| " + " | ".join(headers) + " |")
            out.append("| " + " | ".join("---" for _ in headers) + " |")
            for row in rows:
                out.append("| " + " | ".join(str(cell).replace("\n", " ") for cell in row) + " |")
    return "\n\n".join(out) + "\n"


# --------------------------------------------------------------------------
# DOCX
# --------------------------------------------------------------------------

FONT = "Times New Roman"
MONO = "Consolas"


def _set_run_font(run, name: str, size: float, bold=None, italic=None) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt

    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def _shade(element_pr, fill: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element_pr.append(shd)


def _style_run_font(style, name: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def _add_page_number(paragraph) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    _set_run_font(run, FONT, 12)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "2"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for node in (begin, instr, separate, text, end):
        run._r.append(node)


def _format_paragraph(p, *, indent=1.25, before=0, after=0, line=1.5, align=None) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    p.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY


def _add_code_block(doc, text: str, font_size: float = 9.0, shade: bool = True) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    for raw_line in text.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0.1)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if shade:
            _shade(p._p.get_or_add_pPr(), "F2F2F2")
        run = p.add_run(raw_line if raw_line else " ")
        _set_run_font(run, MONO, font_size)


def _add_table(doc, headers, rows, opts=None) -> None:
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    opts = opts or {}
    font_size = opts.get("font_size", 11.0)
    widths = opts.get("widths")

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Повторять строку заголовка на новой странице.
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for col, header in enumerate(headers):
        cell = table.rows[0].cells[col]
        cell.text = ""
        if widths:
            cell.width = Cm(widths[col])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(1)
        pf.space_after = Pt(1)
        pf.line_spacing = 1.0
        run = p.add_run(header)
        _set_run_font(run, FONT, font_size, bold=True)
        _shade(cell._tc.get_or_add_tcPr(), "D9E2F3")

    for row_data in rows:
        cells = table.add_row().cells
        for col, value in enumerate(row_data):
            cell = cells[col]
            cell.text = ""
            if widths:
                cell.width = Cm(widths[col])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf = p.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.space_before = Pt(1)
            pf.space_after = Pt(1)
            pf.line_spacing = 1.0
            run = p.add_run(str(value))
            _set_run_font(run, FONT, font_size)

    # Небольшой отступ после таблицы.
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 1.0
    spacer_run = spacer.add_run("")
    _set_run_font(spacer_run, FONT, 4)


def build_docx(blocks, path) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(14)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    _style_run_font(normal, FONT)
    npf = normal.paragraph_format
    npf.first_line_indent = Cm(1.25)
    npf.line_spacing = 1.5
    npf.space_before = Pt(0)
    npf.space_after = Pt(0)
    npf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for style_name, size, before, after, align in (
        ("Heading 1", 16.0, 6.0, 12.0, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 2", 14.0, 12.0, 6.0, WD_ALIGN_PARAGRAPH.LEFT),
    ):
        style = doc.styles[style_name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.italic = False
        style.font.color.rgb = RGBColor(0, 0, 0)
        _style_run_font(style, FONT)
        spf = style.paragraph_format
        spf.first_line_indent = Cm(0)
        spf.left_indent = Cm(0)
        spf.space_before = Pt(before)
        spf.space_after = Pt(after)
        spf.line_spacing = 1.5
        spf.keep_with_next = True
        spf.alignment = align

    _add_page_number(section.footer.paragraphs[0])

    pending_page_break = False

    for block in blocks:
        kind = block[0]
        if kind == "pagebreak":
            # Разрыв страницы применяется к следующему заголовку через
            # page_break_before: пустых страниц не возникает.
            pending_page_break = True
            continue
        if kind == "titlepage":
            data = block[1]
            for _ in range(2):
                doc.add_paragraph()
            p = doc.add_paragraph()
            _format_paragraph(p, indent=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0)
            r = p.add_run(data["header"])
            _set_run_font(r, FONT, 24, bold=True)

            p = doc.add_paragraph()
            _format_paragraph(p, indent=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, before=6)
            r = p.add_run(data["subtitle"])
            _set_run_font(r, FONT, 18)

            p = doc.add_paragraph()
            _format_paragraph(p, indent=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5)
            r = p.add_run(data["topic"])
            _set_run_font(r, FONT, 16, bold=True)

            for _ in range(2):
                doc.add_paragraph()

            p = doc.add_paragraph()
            _format_paragraph(p, indent=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5)
            r = p.add_run(data["variant"])
            _set_run_font(r, FONT, 18, bold=True)

            p = doc.add_paragraph()
            _format_paragraph(p, indent=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, before=6)
            r = p.add_run(data["work"])
            _set_run_font(r, FONT, 16)

            for _ in range(5):
                doc.add_paragraph()

            for field in data["fields"]:
                p = doc.add_paragraph()
                _format_paragraph(
                    p, indent=0, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5
                )
                p.paragraph_format.left_indent = Cm(8.5)
                r = p.add_run(field)
                _set_run_font(r, FONT, 14)

            for _ in range(4):
                doc.add_paragraph()

            p = doc.add_paragraph()
            _format_paragraph(p, indent=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0)
            r = p.add_run(data["year"])
            _set_run_font(r, FONT, 14)

        elif kind == "h1":
            heading = doc.add_heading(block[1], level=1)
            if pending_page_break:
                heading.paragraph_format.page_break_before = True
                pending_page_break = False

        elif kind == "h2":
            heading = doc.add_heading(block[1], level=2)
            if pending_page_break:
                heading.paragraph_format.page_break_before = True
                pending_page_break = False

        elif kind in ("p", "p_keepnext"):
            p = doc.add_paragraph()
            _format_paragraph(p)
            if kind == "p_keepnext":
                p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1])
            _set_run_font(r, FONT, 14)

        elif kind == "toc":
            from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER

            for title, page in block[1]:
                p = doc.add_paragraph()
                _format_paragraph(p, indent=0, line=1.5)
                p.paragraph_format.left_indent = Cm(0.75)
                p.paragraph_format.tab_stops.add_tab_stop(
                    Cm(16.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
                )
                r = p.add_run(f"{title}\t{page}")
                _set_run_font(r, FONT, 14)

        elif kind == "bullets":
            for item in block[1]:
                p = doc.add_paragraph()
                _format_paragraph(p)
                r = p.add_run("– " + item)
                _set_run_font(r, FONT, 13.5)

        elif kind == "numbered":
            for i, item in enumerate(block[1], 1):
                p = doc.add_paragraph()
                _format_paragraph(p)
                r = p.add_run(f"{i}. {item}")
                _set_run_font(r, FONT, 13.5)

        elif kind == "caption":
            p = doc.add_paragraph()
            _format_paragraph(
                p, indent=0, before=6, after=4, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT
            )
            p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1])
            _set_run_font(r, FONT, 12, italic=True)

        elif kind == "code":
            _text = block[2]
            if block[1] == "python":
                _add_code_block(doc, _text, font_size=8.5)
            else:
                _add_code_block(doc, _text, font_size=8.5 if block[1] == "text" else 10.0)
            spacer = doc.add_paragraph()
            spacer.paragraph_format.space_before = Pt(0)
            spacer.paragraph_format.space_after = Pt(0)
            spacer.paragraph_format.line_spacing = 1.0
            _set_run_font(spacer.add_run(""), FONT, 6)

        elif kind == "table":
            _add_table(doc, block[1], block[2], block[3] if len(block) > 3 else None)

    doc.core_properties.title = "Отчёт по лабораторной работе № 5, вариант 6 (UDP Ping)"
    doc.core_properties.subject = "Клиент-серверное приложение на Python"
    doc.save(str(path))


def main() -> int:
    server_is_partner = SERVER_FILE.exists()
    server_code = (
        SERVER_FILE.read_text(encoding="utf-8") if server_is_partner else REFERENCE_SERVER
    )
    test_output = TEST_OUTPUT_FILE.read_text(encoding="utf-8")
    blocks = build_blocks(server_code, server_is_partner, test_output)

    MD_FILE.write_text(render_markdown(blocks), encoding="utf-8")
    build_docx(blocks, DOCX_FILE)
    print(f"OK: {MD_FILE}")
    print(f"OK: {DOCX_FILE}")
    print(f"Server listing source: {'server/udp_pinger_server.py' if server_is_partner else 'reference (methodichka 6.3)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
