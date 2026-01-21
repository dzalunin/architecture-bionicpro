import os
from datetime import datetime, timedelta, timezone
from dateutil.parser import isoparse

from airflow.sdk import dag, task, Variable
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.task.trigger_rule import TriggerRule

from clickhouse_driver import Client

# -------------------------------------------------------------------
# Constants
# -------------------------------------------------------------------
UTC = timezone.utc

DAG_ID = "bionicpro_reports_dag"
SCHEDULE = "15 * * * *"
START_DATE = datetime(2025, 1, 1, tzinfo=UTC)


# -------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------
def get_ch_client() -> Client:
    return Client(
        host=os.getenv("CLICKHOUSE_HOST", "clickhouse"),
        port=int(os.getenv("CLICKHOUSE_PORT", "9000")),
        user=os.getenv("CLICKHOUSE_USER", "airflow"),
        password=os.getenv("CLICKHOUSE_PASSWORD", "airflow"),
        database=os.getenv("CLICKHOUSE_DB", "bionicpro"),
        settings={"use_numpy": False},
    )


def ch_dt(dt: datetime) -> str:
    """
    ClickHouse-compatible DateTime string
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S")


# -------------------------------------------------------------------
# DAG
# -------------------------------------------------------------------
@dag(
    dag_id=DAG_ID,
    schedule=SCHEDULE,
    start_date=START_DATE,
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "data-platform",
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["bionicpro", "etl", "reports"],
)
def bionicpro_reports():

    # ---------------------------------------------------------------
    # 1. Extract + Load CRM → ClickHouse (ODS)
    # ---------------------------------------------------------------
    @task
    def extract_load_crm():
        pg_hook = PostgresHook(postgres_conn_id="crm_postgres")
        
        initial_load = Variable.get("INITIAL_LOAD", default="true").lower() == "true"
        if initial_load:
            watermark = datetime(1970, 1, 1, tzinfo=UTC)
        else:
            watermark_raw = Variable.get(
            "CRM_WATERMARK", default="1970-01-01T00:00:00"
            )
            watermark = isoparse(watermark_raw)
            if watermark.tzinfo is None:
                watermark = watermark.replace(tzinfo=UTC)
            else:
                watermark = watermark.astimezone(UTC)

        upper_bound = datetime.now(UTC) + timedelta(minutes=5)

        sql = """
            SELECT
                customer_id,
                full_name,
                email,
                country,
                updated_at
            FROM customers
            WHERE updated_at > %s
              AND updated_at <= %s
            ORDER BY updated_at
        """

        rows = pg_hook.get_records(
            sql,
            parameters=(watermark, upper_bound),
        )

        if not rows:
            return "no_new_crm_data"

        ch = get_ch_client()
        ch.execute(
            """
            INSERT INTO bionicpro.ods_crm_customers
            (customer_id, full_name, email, country, updated_at)
            VALUES
            """,
            rows,
        )

        max_updated = max(r[-1] for r in rows)
        if max_updated.tzinfo is None:
            max_updated = max_updated.replace(tzinfo=UTC)
        else:
            max_updated = max_updated.astimezone(UTC)

        Variable.set(
            "CRM_WATERMARK",
            max_updated.isoformat(),
        )

        return f"loaded_{len(rows)}_crm_rows"

    # ---------------------------------------------------------------
    # 2. Refresh Data Mart (user daily telemetry)
    # ---------------------------------------------------------------
    @task
    def refresh_user_mart():
        days_back = int(Variable.get("AGG_DAYS_BACK", default="100"))

        ch = get_ch_client()

        now_utc = datetime.now(UTC)
        end_dt = (now_utc + timedelta(days=1)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        start_dt = end_dt - timedelta(days=days_back)

        # Delete overlapping window
        ch.execute(
            """
            ALTER TABLE bionicpro.dm_user_daily_telemetry
            DELETE
            WHERE event_date >= toDate(%(start)s)
              AND event_date <  toDate(%(end)s)
            """,
            {
                "start": start_dt.date().isoformat(),
                "end": end_dt.date().isoformat(),
            },
        )

        # Rebuild mart
        ch.execute(
            """
            INSERT INTO bionicpro.dm_user_daily_telemetry
            SELECT
                toDate(t.ts)                    AS event_date,
                t.customer_id                  AS customer_id,
                t.prosthesis_id                AS prosthesis_id,
                any(c.full_name)               AS full_name,
                any(c.country)                 AS country,
                count()                        AS events_cnt,
                sum(t.is_error)                AS error_events_cnt,
                avg(t.response_ms)             AS avg_response_ms,
                quantile(0.95)(t.response_ms)  AS p95_response_ms,
                avg(t.battery_level)           AS avg_battery_level,
                now()                          AS last_update
            FROM bionicpro.raw_telemetry_events t
            LEFT JOIN bionicpro.ods_crm_customers c
              ON c.customer_id = t.customer_id
            WHERE t.ts >= toDateTime(%(start)s)
              AND t.ts <  toDateTime(%(end)s)
            GROUP BY
                event_date,
                customer_id,
                prosthesis_id
            """,
            {
                "start": ch_dt(start_dt),
                "end": ch_dt(end_dt),
            },
        )

        return "mart_refreshed"

    # ---------------------------------------------------------------
    # 3. Done marker
    # ---------------------------------------------------------------
    @task(trigger_rule=TriggerRule.ALL_DONE)
    def done():
        return "ok"

    extract_load_crm() >> refresh_user_mart() >> done()


dag = bionicpro_reports()
