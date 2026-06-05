
#Moves landing tables to hub

import pathlib

from airflow import DAG
from airflow.utils.dates import days_ago, timedelta
from airflow.providers.google.cloud.operators.bigquery import BigQueryExecuteQueryOperator, BigQueryCreateEmptyDatasetOperator


with DAG(
    dag_id='landing-to-hub-dag',
    default_args={
        'start_date': days_ago(1),
        'retries': 0,
    },
    schedule_interval=timedelta(minutes=5),
    catchup=False
) as dag:
    query_path = pathlib.Path(__file__).resolve().parent / 'landing_to_hub_query.sql'
    with open(query_path) as f:
        landing_to_hub_query = f.read()



    task = BigQueryExecuteQueryOperator(
        task_id='landing-to-hub',
        sql=landing_to_hub_query,
        use_legacy_sql=False
    )


