# Net_project

Лабораторная работа №5, **вариант 6** — клиент-серверное приложение «UDP Ping»
на языке Python (только стандартная библиотека).

Клиент отправляет 10 эхо-запросов по UDP, ждёт ответ не дольше 1 секунды,
печатает ответ сервера и время оборота (RTT) либо `Request timed out`;
сервер имитирует потери пакетов и возвращает сообщение в верхнем регистре.

## Состав репозитория

```text
Net_project/
├── client/
│   └── udp_ping_client.py          # клиентская часть (вариант 6)
├── server/
│   └── udp_pinger_server.py        # серверная часть (ведёт серверная сторона)
├── tests/
│   └── test_udp_ping_client.py     # автотесты клиента с мок UDP-сервером
├── docs/
│   ├── protocol.md                 # контракт клиент ↔ сервер
│   ├── coordination.md             # роли, статус и журнал взаимодействия
│   ├── report.md                   # текст отчёта (исходник)
│   ├── report.docx                 # отчёт для печати (Word)
│   └── report.pdf                  # отчёт для печати (PDF)
└── README.md
```

## Быстрый старт

Терминал 1 (сервер):

```bash
python server/udp_pinger_server.py
```

Терминал 2 (клиент):

```bash
python client/udp_ping_client.py 127.0.0.1 --port 12000
```

Параметры клиента: `[host] [--port PORT] [--count N] [--timeout SEC]`
(по умолчанию: `127.0.0.1`, `12000`, `10`, `1.0`).

## Тесты

```bash
python -m unittest discover -s tests -v
```

Всего 14 тестов: 10 тестов клиента (`tests/test_udp_ping_client.py`, мок
UDP-сервера) и 4 теста сервера (`tests/test_server.py`). Результат последнего
прогона: `Ran 14 tests in 2.216s — OK`.

## Документация

* Протокол и критерии приёмки — [docs/protocol.md](docs/protocol.md)
* Координация двух OpenCode — [docs/coordination.md](docs/coordination.md)
* Отчёт — [docs/report.docx](docs/report.docx), [docs/report.pdf](docs/report.pdf)

## Роли

* **Клиентская часть** (`client/`, `tests/`, отчёт, протокол) — этот агент.
* **Серверная часть** (`server/`) — второй OpenCode; взаимодействие ведётся
  через `docs/coordination.md`, Issues и коммиты репозитория.
