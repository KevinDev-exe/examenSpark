"""Funciones para persistir DataFrames en PostgreSQL (PySpark y pandas).

Incluye:
- `save_spark_df_to_postgres`: usa escritura JDBC desde Spark (requiere driver JDBC en el classpath).
- `save_pandas_df_to_postgres`: usa SQLAlchemy + pandas.to_sql.
"""
from typing import Dict
from pyspark.sql import DataFrame as SparkDataFrame
import pandas as pd


def save_spark_df_to_postgres(df: SparkDataFrame, jdbc_url: str, table: str, properties: Dict[str, str], mode: str = 'append') -> None:
    """Guarda un Spark DataFrame en una tabla PostgreSQL mediante JDBC.

    Ejemplo de `jdbc_url`: "jdbc:postgresql://localhost:5432/mi_base"
    properties debe contener al menos: {'user': 'usuario', 'password': 'clave', 'driver': 'org.postgresql.Driver'}
    NOTE: Para que esto funcione localmente debes tener el driver JDBC (postgresql-*.jar) en el classpath de Spark.
    """
    df.write.jdbc(url=jdbc_url, table=table, mode=mode, properties=properties)


def save_pandas_df_to_postgres(df: pd.DataFrame, engine_url: str, table: str, if_exists: str = 'append') -> None:
    """Guarda un pandas DataFrame en PostgreSQL usando SQLAlchemy.

    `engine_url` ejemplo: 'postgresql+psycopg2://user:password@localhost:5432/mi_base'
    """
    from sqlalchemy import create_engine

    engine = create_engine(engine_url)
    df.to_sql(table, con=engine, if_exists=if_exists, index=False)
