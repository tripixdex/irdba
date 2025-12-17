Intelligent Relational Database Builder (IRDBA)
Описание проекта (RU)

IRDBA — это интеллектуальное приложение для автоматического проектирования и создания реляционной базы данных на основе CSV-файлов.

Проект анализирует структуру данных, автоматически определяет:

типы столбцов,

первичные ключи (PK),

внешние ключи (FK),

зависимости между таблицами,

после чего:

генерирует корректный SQL DDL,

создаёт базу данных SQLite,

загружает данные,

предоставляет доступ к БД как из Python, так и из C.

Проект реализует полный цикл:

CSV → анализ данных → схема БД → SQL → рабочая база данных

Цели проекта

Проект разработан в рамках учебного задания и решает следующие задачи:

Написать Python-скрипт, который:

создаёт базу данных на основе предоставленных файлов,

наполняет её данными,

автоматически проектирует схему.

Реализовать доступ к этой же базе данных на языке C
и выполнить тестовый SQL-запрос.

Архитектура решения
CSV файлы
   ↓
CSV Profiler
   ↓
Column Statistics
   ↓
Primary Key Detection
   ↓
Foreign Key Detection
   ↓
Schema Design
   ↓
DDL Generator
   ↓
SQLite Database
   ↓
Python / C Clients

Структура проекта
irdba/
├── src/
│   ├── profiling/        # Анализ CSV
│   ├── schema/           # Проектирование схемы
│   ├── runtime/          # Исполнение SQL
│   └── utils/
│
├── tests/                # Unit / Contract / Integration tests
│
├── data/
│   ├── customer.csv
│   └── orders.csv
│
├── create_db.py          # Главная точка входа (Python)
├── database.db           # SQLite база данных
│
├── c_runtime/
│   ├── main.c            # Клиент на C
│   └── demo_c_sqlite     # Скомпилированный бинарник
│
└── README.md

Как запустить проект (Python)
1. Создание базы данных
python create_db.py


Результат:

автоматически создаётся database.db

таблицы создаются на основе CSV

данные загружаются

выполняется демонстрационный SQL-запрос

Пример вывода:

=== DEMO QUERY RESULT ===
(1, 'Иванов А.А.')
(2, 'Петров Б.Б.')
(3, 'Сидоров В.В.')

Как проверить базу данных вручную
sqlite3 database.db

.tables
.schema customer
SELECT COUNT(*) FROM customer;
SELECT * FROM orders;

Доступ к БД на языке C
Компиляция
cd c_runtime
gcc main.c -o demo_c_sqlite -lsqlite3

Запуск
./demo_c_sqlite

Пример результата
имя = Иванов А.А.
total_amount = 300

имя = Петров Б.Б.
total_amount = 150


Данный пример демонстрирует:

подключение к существующей БД,

выполнение JOIN-запроса,

агрегацию данных.

Автоматическое тестирование

В проекте реализованы:

unit-тесты

контрактные тесты

интеграционные тесты

проверки целостности проекта

Запуск всех тестов:

python -m pytest

Почему это не просто скрипт

В отличие от обычного скрипта:

схема БД не захардкожена

первичные и внешние ключи выводятся автоматически

система устойчива к изменению входных данных

присутствует строгая тестовая база

реализован реальный доступ из языка C

Возможности расширения

Поддержка PostgreSQL / MySQL

Использование локальных LLM для:

семантического анализа столбцов

улучшения FK-детекции

Web-интерфейс (drag-and-drop CSV)

GUI в стиле минимализма Apple

English Summary
Intelligent Relational Database Builder (IRDBA)

IRDBA is an intelligent system that automatically builds a relational SQLite database from CSV files.

It:

profiles data,

detects primary and foreign keys,

generates SQL schema,

creates and populates the database,

provides access via Python and C.

The project demonstrates:

data-driven schema inference,

relational modeling,

low-level database access in C.

Final Notes

This project demonstrates not only programming skills, but also:

understanding of database design principles,

software architecture,

testing discipline,

system-level thinking.