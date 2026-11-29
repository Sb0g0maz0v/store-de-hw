import argparse
import os
from datetime import datetime, timedelta

from pyspark.sql import functions as F
from pyspark.sql import SparkSession


PG = dict(
    host='postgres',
    port=5432,
    dbname=os.environ.get('POSTGRES_DB'),
    user=os.environ.get('POSTGRES_USER'),
    password=os.environ.get('POSTGRES_PASSWORD'),
)

BUCKET = 'de-course'
PAYMENTS_PATH = f"s3a://{BUCKET}/raw/payments"


def sink_has_data(spark: SparkSession, path: str) -> bool:
    """True, если в приёмнике уже есть данные."""
    try:
        return spark.read.parquet(path).limit(1).count() > 0
    except Exception:
        return False


spark = (
    SparkSession.builder
    .config("spark.hadoop.fs.s3a.endpoint", os.environ.get('MINIO_ENDPOINT'))
    .config("spark.hadoop.fs.s3a.access.key", os.environ.get('MINIO_ROOT_USER'))
    .config("spark.hadoop.fs.s3a.secret.key", os.environ.get('MINIO_ROOT_PASSWORD'))
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .config("spark.sql.sources.partitionOverwriteMode", "dynamic")  # перезапись только затронутых партиций
    .getOrCreate()
)

parser = argparse.ArgumentParser()
parser.add_argument("--load-date", required=True, help="Дата запуска загрузки, ГГГГ-ММ-ДД")
args = parser.parse_args()

load_date = datetime.strptime(args.load_date, "%Y-%m-%d").date()
start_date = load_date - timedelta(days=3)

jdbc = dict(
    url=f"jdbc:postgresql://{PG['host']}:{PG['port']}/{PG['dbname']}",
    user=PG['user'],
    password=PG['password'],
    driver='org.postgresql.Driver',
)

if sink_has_data(spark, PAYMENTS_PATH):
    print(f"Приёмник не пуст — инкремент [{start_date} .. {load_date})")
    where = f"""
        WHERE (paid_at >= '{start_date}'::timestamp
          AND paid_at <  '{load_date}'::timestamp)
           OR paid_at IS NULL
    """
else:
    print("Данных в приёмнике нет — полная загрузка таблицы")
    where = ""


# Читаем данные за 3 последних дня (учебное допущение, что данные могут изменяться в течение 3-х дней)
query = f"""
    SELECT payment_id
         , order_id
         , paid_at
         , payment_status
         , amount
    FROM public.payments
    {where}
"""

df_payments = (
    spark.read.format("jdbc")
    .option("query", query)
    .options(**jdbc)
    .load()
)

# Партиционирование: paid_dt = date(paid_at)
df_payments = df_payments.withColumn("paid_dt", F.to_date("paid_at"))

# Перезапись: благодаря dynamic overwrite перезаписываются только 3 затронутые партиции
(
    df_payments.write
    .format("parquet")
    .mode("overwrite")
    .partitionBy("paid_dt")
    .save(PAYMENTS_PATH)
)

print(f"Сохранено: {PAYMENTS_PATH}")


#в файле из practice_7 уже и так почти все что нужно для зажания 1.3 было я просто подробнее объяснию его 4 пункт и про с paid_at IS NULL
#тут используем partitionOverwriteMode=dynamic потому что нужно перезаписывать только данные из датафрейма который 3 дня 
#если бы был mode("overwrite") статик все бы кроме текущего датафрейма удалилось бы итолько он перезаписался
#с динамик перезаписываются только папки партиции из текущего датафрейма а всо остальное не меняется
#про paid_at IS NULL тк здесь партицая по дате ".partitionBy("paid_dt")" spark для NULL значения тк не создает папку с таким именем испольхует папку __HIVE_DEFAULT_PARTITION__ эта партиция всегда перечитывается при запуске как и должно быть
#тк такие платежи могут измениться в любой момент как сказанно в условии