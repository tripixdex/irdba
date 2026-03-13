# IRDBA — Intelligent Relational Database Builder

## Что это
IRDBA — CLI‑инструмент, который автоматически строит и наполняет **SQLite‑БД** на основе CSV‑файлов, показывает структуру таблиц и даeт интерактивный SQL‑REPL.

## Возможности
- Анализ CSV и вывод предварительной схемы
- Генерация DDL и создание SQLite БД
- Просмотр схемы (таблицы/колонки/PK/FK)
- Отчет качества данных
- Интерактивный SQL
- Демонстрационный C‑компонент

## Быстрый старт
1) Установить зависимости:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
2) Запустить меню:
```bash
make run
```
3) В меню:
   - `1` выбрать папку с CSV (по умолчанию `data/raw`)
   - `2` анализировать данные
   - `3` собрать БД (создаст `database/irdba.sqlite` и `database/schema.sql`)
   - `6` открыть SQL‑консоль

## Демо‑скрипт
```bash
bash scripts/demo.sh
```
Сценарий создаст `database/demo.sqlite` и `database/demo_schema.sql` и выполнит несколько запросов.

## Тесты
```bash
make test
```

## C‑runtime
1) Сначала соберите БД через меню (пункт 3).
2) Затем запустите:
```bash
make c-run
```

## Документация
- `docs/WEB_DEMO.md` — сценарий для web‑интерфейса.
- `docs/INSTRUCTIONS.md` — запуск, демонстрация, ручное тестирование.
- `docs/SHOWCASE.md` — готовый сценарий выступления (Web UI).
- `docs/DB_THEORY_REPORT.md` — обоснование по теории БД.

## UI
- Браузер (Streamlit): `bash scripts/web_demo.sh` или `bash scripts/run_web.sh`

## Скрипты для задания
- Python: `python scripts/build_db.py`
- C: `make c-run` (создает `database/irdba_c.sqlite` и выполняет тестовый запрос)
