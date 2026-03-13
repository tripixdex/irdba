# IRDBA запуск и демонстрация

## Быстрый запуск
1) Установить зависимости:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Примечание: для терминального UI нужен пакет `textual` (входит в requirements).
2) Запустить CLI:
```bash
make run
```

## Демонстрация для преподавателя (Web UI)
```bash
bash scripts/run_web.sh
```
Ожидаемо:
- откроется браузер с вкладками Upload/Build/Schema/SQL
- после Build DB создаются `database/irdba.sqlite` и `database/schema.sql`

## Ручное тестирование (с ожидаемыми результатами)
1) **Upload CSVs**
   - Действие: открыть вкладку **Upload CSVs**.
   - Ожидание: видно описание загрузки и поле для файлов.

2) **Загрузка CSV**
   - Действие: загрузить все файлы из `data/raw`.
   - Ожидание: сообщение об успешной загрузке и превью таблиц.

3) **Build DB**
   - Действие: открыть вкладку **Build DB** и нажать кнопку запуска (Build/Run).
   - Ожидание: в логе появляются шаги сборки и путь к `database/irdba.sqlite`.

4) **Schema Explorer**
   - Действие: открыть вкладку **Schema Explorer**.
   - Ожидание: список таблиц, для каждой — колонки и признак PK; FK если найдены.

5) **SQL Console**
   - Действие: открыть вкладку **SQL Console**, выполнить:
     ```sql
     SELECT COUNT(*) AS orders_count FROM orders;
     ```
   - Ожидание: таблица с `orders_count` и значением больше 0.

6) **Download artifacts**
   - Действие: кнопки скачивания `irdba.sqlite` и `schema.sql`.
   - Ожидание: браузер скачивает файлы.

7) **Авто‑проверка корректности данных**
   - Действие: `bash scripts/web_verify.sh`
   - Ожидание: совпадают row counts CSV и БД, `foreign_key_check` пустой.

## Форма отчета
Используй `docs/WEB_TEST_REPORT.md`

## Команды для быстрого показа
1) Web UI (браузер): `bash scripts/run_web.sh`
2) Авто‑проверка корректности: `bash scripts/web_verify.sh`

## Скрипты по заданию
1) Python:
```bash
python scripts/build_db.py
```
Ожидание: создаются `database/irdba.sqlite` и `database/schema.sql`.

2) C:
```bash
make c-run
```
Ожидание: создается `database/irdba_c.sqlite`, печатается тестовый запрос.

## SQL запросы для проверки (вкладка SQL Console)
Выполни по очереди:
```sql
SELECT COUNT(*) AS orders_count FROM orders;
```
Ожидание: значение > 0.

```sql
SELECT customer_id, SUM(total_price) AS total_spent
FROM orders
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 5;
```
Ожидание: 5 строк с наибольшей суммой.

```sql
SELECT d."статус" AS status, COUNT(*) AS deliveries
FROM deliveries d
GROUP BY d."статус"
ORDER BY deliveries DESC;
```
Ожидание: распределение статусов доставки.

```sql
SELECT o.order_date AS date,
       COUNT(*) AS orders,
       SUM(o.total_price) AS revenue
FROM orders o
GROUP BY o.order_date
ORDER BY o.order_date DESC
LIMIT 5;
```
Ожидание: последние даты, число заказов и выручка.

```sql
SELECT p."наименование", SUM(o.quantity) AS units
FROM orders o
JOIN product p ON p."товар_id" = o.product_id
GROUP BY p."наименование"
ORDER BY units DESC
LIMIT 5;
```
Ожидание: топ‑5 товаров по количеству.

## Готовый сценарий выступления
См. `docs/SHOWCASE.md` (Web UI).
