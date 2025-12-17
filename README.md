# IRDBA — Intelligent Relational Database Builder

## 📌 Что это
ICDB — CLI‑инструмент, который автоматически строит и наполняет **SQLite‑БД** на основе произвольных CSV‑файлов, предоставляет интерфейс для обзора схемы и интерактивный SQL‑REPL.

## 🚀 Возможности
✔ Автоматический анализ CSV
✔ Генерация схемы данных
✔ Вставка данных в БД
✔ SQL‑интерактив
✔ Тесты и CI
✔ Пример C‑компонента

## 🛠️ Как запустить
1) Клонировать репо
```bash
git clone git@github.com:tripixdex/irdba.git
cd irdba

    Создать виртуальное окружение

conda create -n icdb python=3.13
conda activate icdb
pip install -r requirements.txt

    Импортировать CSV

PYTHONPATH="$PWD:$PWD/src" python -m src.cli.menu import --files data/raw/*.csv

    Интерактив SQL

PYTHONPATH="$PWD:$PWD/src" python -m src.cli.menu sql

🧪 Тесты

Запуск:

pytest --cov

🗂️ Структура

Описание основных директорий и назначение.
📌 Contributions

Пожалуйста, следуй Contributing.md (см. ниже).
📄 Лицензия

MIT License (если применимо)
