# Отчет тестирования Web UI

Проект: IRDBA Web UI
Дата: 23.12.25
Тестировал: Гуров В.А.
Версия/коммит: ?

## Окружение
- ОС: ___
- Python: ___
- Браузер: ___
- Команда запуска: `bash scripts/run_web.sh`

## Чек‑лист и результаты
1) Запуск приложения
- Шаг: выполнить `bash scripts/run_web.sh`
- Ожидание: открывается `http://localhost:8501`
- Факт: открылся  Результат: PASS

2) Upload CSVs — загрузка файлов
- Шаг: загрузить все CSV из `data/raw`
- Ожидание: превью таблиц, сообщение об успешной загрузке
- Факт: вижу  Результат: PASS

3) Build DB — сборка базы
- Шаг: открыть вкладку **Build DB**, нажать кнопку сборки
- Ожидание: лог с этапами, создание `database/irdba.sqlite` и `database/schema.sql`
- Факт: Starting build pipeline...
Using data directory: /var/folders/8y/2hybtl_s3j9d02mwk4n6xhj40000gn/T/irdba_upload_7n5xx66j
Analyzing CSV files...
Detected tables: customer, deliveries, employees, orders, product, warehouses
Generating DDL and creating SQLite database...
Database created at /Users/vladgurov/Desktop/study/Data_base/irdba/database/demo.sqlite
Schema written to /Users/vladgurov/Desktop/study/Data_base/irdba/database/demo_schema.sql
Build finished.  Результат: PASS (сформировались документы demo_schema.sql и demo.sqlite, загрузил их в эту папку)

4) Schema Explorer — обзор схемы
- Шаг: открыть вкладку **Schema Explorer**
- Ожидание: таблицы с колонками и PK, FK если найдены
- Факт: есть таблицы (но я не знаю как проверить что система правильно собирает базу данных, проверь это как-нибудь!!!)  Результат: PASS (?)

5) SQL Console — запрос
- Шаг: выполнить
```sql
SELECT COUNT(*) AS orders_count FROM orders;
```
- Ожидание: таблица с `orders_count` > 0
- Факт: первая колонка без имени показала 0, вторая колонка "orders_count" показакла значение 500 Результат: PASS (?)

6) Download — выгрузка артефактов
- Шаг: нажать `Download irdba.sqlite` и `Download schema.sql`
- Ожидание: файлы скачиваются
- Факт: скачиваются, прилагаю  Результат: PASS

7) Авто‑проверка данных
- Шаг: выполнить `bash scripts/web_verify.sh`
- Ожидание: совпадают row counts CSV и БД, `foreign_key_check` пустой
- Факт: ___  Результат: PASS / FAIL

## Итог
- Общий результат: PASS
- Комментарии: вроде норм, но не уверен в правильности работы системы именно в теории баз данных (в эту же папку прикрепляю книги по sql и бд, ознакомься с ними и проверь, что наша система соблюдает все правила и работает чеитко по науке! также при демонстрации преподу я должен аргументировать каждый шаг моей системы на основе теории баз данных, подготовь необходимый отчет!)
