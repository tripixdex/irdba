CREATE TABLE customer (
  customer_id INTEGER NOT NULL,
  имя TEXT NOT NULL,
  дата_регистрации TEXT NOT NULL,
  region_id INTEGER NOT NULL,
  PRIMARY KEY (customer_id)
);
CREATE TABLE deliveries (
  заказ_id INTEGER NOT NULL,
  дата_доставки TEXT NOT NULL,
  статус TEXT NOT NULL,
  сотрудник_id INTEGER NOT NULL,
  склад_id INTEGER NOT NULL,
  PRIMARY KEY (заказ_id)
);
CREATE TABLE employees (
  employee_id INTEGER NOT NULL,
  имя TEXT NOT NULL,
  region_id INTEGER NOT NULL,
  PRIMARY KEY (employee_id)
);
CREATE TABLE orders (
  order_id INTEGER NOT NULL,
  customer_id INTEGER NOT NULL,
  product_id INTEGER NOT NULL,
  quantity INTEGER NOT NULL,
  unit_price INTEGER NOT NULL,
  total_price INTEGER NOT NULL,
  order_date TEXT NOT NULL,
  PRIMARY KEY (order_id)
);
CREATE TABLE product (
  товар_id INTEGER NOT NULL,
  наименование TEXT NOT NULL,
  категория_id INTEGER NOT NULL,
  регион_продажи TEXT NOT NULL,
  PRIMARY KEY (товар_id)
);
CREATE TABLE warehouses (
  склад_id INTEGER NOT NULL,
  местоположение TEXT NOT NULL,
  region_id INTEGER NOT NULL,
  PRIMARY KEY (склад_id)
);
