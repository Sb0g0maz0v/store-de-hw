from pathlib import Path
from datetime import datetime

from airflow.decorators import dag, task
from airflow.operators.python import get_current_context
from airflow.providers.trino.hooks.trino import TrinoHook


SQL_DIR = Path("/opt/hw3/sql")


@dag(
    dag_id="hw3_shop",
    schedule="@daily",
    start_date=datetime(2026, 2, 28),
    catchup=True,
    max_active_runs=1,
    tags=["hw3", "shop"],
    default_args={"retries": 2, "retry_delay_sec": 60},
)
def hw3_shop():

    @task
    def staging():
        sql = (SQL_DIR / "staging.sql").read_text(encoding="utf-8")
        TrinoHook(trino_conn_id="trino_shop").run(sql, split_statements=True)

    @task
    def intermediate():
        sql = (SQL_DIR / "intermediate.sql").read_text(encoding="utf-8")
        TrinoHook(trino_conn_id="trino_shop").run(sql, split_statements=True)

    @task
    def facts():
        day = get_current_context()["ds"]
        sql = (SQL_DIR / "facts.sql").read_text(encoding="utf-8")
        TrinoHook(trino_conn_id="trino_shop").run(
            sql.replace("{{ ds }}", day), split_statements=True
        )

    @task
    def dimensions():
        sql = (SQL_DIR / "dimensions.sql").read_text(encoding="utf-8")
        TrinoHook(trino_conn_id="trino_shop").run(sql, split_statements=True)

    @task
    def check():
        day = get_current_context()["ds"]
        sql = (SQL_DIR / "check_day.sql").read_text(encoding="utf-8")
        violations = TrinoHook(trino_conn_id="trino_shop").get_records(
            sql.replace("{{ ds }}", day)
        )
        if violations:
            raise ValueError(f"Нарушения за {day}: {violations}")

    staging() >> intermediate() >> facts() >> dimensions() >> check()


hw3_shop()