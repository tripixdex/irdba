# Финальный отчет по системе IRDBA (для преподавателя)

## 1) Цель проекта
Построить систему, которая:
1) автоматически создает SQLite‑БД на основе CSV‑файлов,
2) наполняет БД данными,
3) предоставляет Web‑интерфейс для проверки,
4) имеет реализацию на C с тестовым запросом.

## 2) Соответствие требованиям задания
### Требование 1: Python‑скрипт создания БД и загрузки данных
Реализовано:
- Скрипт: `scripts/build_db.py`
- Логика: `src/runtime/demo_runner.py` → `build_database(...)`
  - анализ CSV,
  - генерация DDL,
  - создание SQLite,
  - загрузка данных.

Команда:
```bash
python scripts/build_db.py
```
Ожидаемо: создаются `database/irdba.sqlite` и `database/schema.sql`.

### Требование 2: C‑реализация + тестовый запрос
Реализовано:
- Код: `c_runtime/main.c`
- Функции:
  - читает CSV из `data/raw`,
  - создает SQLite `database/irdba_c.sqlite`,
  - выполняет тестовый запрос (Top‑5 клиентов по сумме).

Команда:
```bash
make c-run
```
Ожидаемо: вывод результата запроса и сообщение об успешном выполнении.

## 3) Web UI и проверка функционала
Запуск:
```bash
bash scripts/run_web.sh
```
Ожидаемо: открывается `http://localhost:8501`.

Функции Web UI:
1) Upload CSVs — загрузка файлов, превью и профилирование.
2) Build DB — создание БД и лог процесса.
3) Schema Explorer — просмотр таблиц, колонок, PK/FK.
4) SQL Console — выполнение запросов.
5) Download — скачивание `irdba.sqlite` и `schema.sql`.

## 4) Проверка корректности данных
Авто‑проверка:
```bash
bash scripts/web_verify.sh
```
Что проверяется:
- совпадение количества строк CSV и таблиц в БД,
- отсутствие нарушений FK (`PRAGMA foreign_key_check`).

## 5) SQL‑запросы для демонстрации
В Web UI → SQL Console выполнить:
```sql
SELECT COUNT(*) AS orders_count FROM orders;
```
```sql
SELECT customer_id, SUM(total_price) AS total_spent
FROM orders
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 5;
```
```sql
SELECT d."статус" AS status, COUNT(*) AS deliveries
FROM deliveries d
GROUP BY d."статус"
ORDER BY deliveries DESC;
```
```sql
SELECT o.order_date AS date,
       COUNT(*) AS orders,
       SUM(o.total_price) AS revenue
FROM orders o
GROUP BY o.order_date
ORDER BY o.order_date DESC
LIMIT 5;
```
```sql
SELECT p."наименование", SUM(o.quantity) AS units
FROM orders o
JOIN product p ON p."товар_id" = o.product_id
GROUP BY p."наименование"
ORDER BY units DESC
LIMIT 5;
```

## 6) Теоретическое обоснование
Подробный отчет по теории БД:
- `docs/DB_THEORY_REPORT.md`

Кратко:
- 1NF соблюдена (атомарные значения CSV),
- PK обеспечивает сущностную целостность,
- FK проверяются `PRAGMA foreign_key_check`,
- нормализация выше 1NF зависит от исходных CSV (система их не декомпозирует).

## 7) Репозиторий приведен в порядок
Удалены:
- runtime‑артефакты и кэш,
- дублирующие UI‑версии,
- устаревшие demo‑скрипты.

Оставлено только Web‑версия и необходимые скрипты.

## 8) Быстрая демонстрация
1) Web UI:
```bash
bash scripts/run_web.sh
```
2) Python‑скрипт:
```bash
python scripts/build_db.py
```
3) C‑реализация:
```bash
make c-run
```
