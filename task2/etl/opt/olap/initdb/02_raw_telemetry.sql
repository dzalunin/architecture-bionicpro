CREATE TABLE IF NOT EXISTS bionicpro.raw_telemetry_events
(
  ts              DateTime,
  customer_id     String,
  prosthesis_id   String,
  response_ms     UInt32,
  is_error        UInt8,
  battery_level   Float32
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(ts)
ORDER BY (customer_id, prosthesis_id, ts);
