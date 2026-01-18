CREATE DATABASE IF NOT EXISTS bionicpro;

CREATE TABLE IF NOT EXISTS bionicpro.ods_crm_customers
(
  customer_id String,
  full_name   String,
  email       String,
  country     String,
  updated_at  DateTime
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY customer_id;
