CREATE TABLE IF NOT EXISTS "customer" (
  "customer_id" INTEGER PRIMARY KEY NOT NULL,
  "имя" TEXT NOT NULL,
  "дата_регистрации" TEXT NOT NULL,
  "region_id" INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS "deliveries" (
  "заказ_id" INTEGER PRIMARY KEY NOT NULL,
  "дата_доставки" TEXT NOT NULL,
  "статус" TEXT NOT NULL,
  "сотрудник_id" INTEGER NOT NULL,
  "склад_id" INTEGER NOT NULL,
  FOREIGN KEY("склад_id") REFERENCES "warehouses"("склад_id")
);

CREATE TABLE IF NOT EXISTS "employees" (
  "employee_id" INTEGER PRIMARY KEY NOT NULL,
  "имя" TEXT NOT NULL,
  "region_id" INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS "orders" (
  "order_id" INTEGER PRIMARY KEY NOT NULL,
  "customer_id" INTEGER NOT NULL,
  "product_id" INTEGER NOT NULL,
  "quantity" INTEGER NOT NULL,
  "unit_price" INTEGER NOT NULL,
  "total_price" INTEGER NOT NULL,
  "order_date" TEXT NOT NULL,
  FOREIGN KEY("customer_id") REFERENCES "customer"("customer_id")
);

CREATE TABLE IF NOT EXISTS "product" (
  "товар_id" INTEGER PRIMARY KEY NOT NULL,
  "наименование" TEXT NOT NULL,
  "категория_id" INTEGER NOT NULL,
  "регион_продажи" TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS "warehouses" (
  "склад_id" INTEGER PRIMARY KEY NOT NULL,
  "местоположение" TEXT NOT NULL,
  "region_id" INTEGER NOT NULL
);