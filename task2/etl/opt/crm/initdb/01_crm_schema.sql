-- Клиенты CRM
CREATE TABLE IF NOT EXISTS customers (
  customer_id  TEXT PRIMARY KEY,
  full_name    TEXT        NOT NULL,
  email        TEXT        NOT NULL,
  country      TEXT        NOT NULL,
  updated_at   TIMESTAMP   NOT NULL
);

-- Для инкрементальной выгрузки в ETL
CREATE INDEX IF NOT EXISTS idx_customers_updated_at
  ON customers (updated_at);
