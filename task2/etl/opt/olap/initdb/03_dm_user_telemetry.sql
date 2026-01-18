CREATE TABLE IF NOT EXISTS bionicpro.dm_user_daily_telemetry
(
    event_date          Date,
    customer_id         String,
    prosthesis_id       String,

    full_name           String,
    country             String,

    events_cnt          UInt64,
    error_events_cnt    UInt64,
    avg_response_ms     Float64,
    p95_response_ms     Float64,
    avg_battery_level   Float64,

    last_update         DateTime
)
ENGINE = ReplacingMergeTree(last_update)
PARTITION BY toYYYYMM(event_date)
ORDER BY
(
    event_date,
    customer_id,
    prosthesis_id
);
