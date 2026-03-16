from pyspark.sql import SparkSession
from pyspark.sql import DataFrame
from .cleaning import limpiar_dataset
import os


def crear_spark(app_name: str = "ETL_Concesionario") -> SparkSession:
    """Crea y devuelve una SparkSession minimalista."""
    return SparkSession.builder.appName(app_name).getOrCreate()


def cargar_csv(spark: SparkSession, path: str, sep: str = ",") -> DataFrame:
    """Carga un CSV con inferSchema y encabezado."""
    return spark.read.option("header", True).option("sep", sep).option("inferSchema", True).csv(path)


def guardar_parquet(df: DataFrame, path: str) -> None:
    """Guarda DataFrame en formato Parquet (sobrescribe si existe)."""
    # crear carpeta si es ruta de archivo
    base = os.path.dirname(path)
    if base and not os.path.exists(base):
        os.makedirs(base)
    df.write.mode("overwrite").parquet(path)


def pipeline(input_path: str, output_path: str, sep: str = ",", price_policy: str = "keep") -> dict:
    """Ejecuta pipeline: carga, limpieza y guardado.

    Parámetros:
    - `price_policy`: 'keep' | 'abs' | 'drop' (ver `cleaning.limpiar_dataset`)

    Devuelve un diccionario con metadata.
    """
    spark = crear_spark()
    df = cargar_csv(spark, input_path, sep=sep)
    df_limpio = limpiar_dataset(df, price_policy=price_policy)
    guardar_parquet(df_limpio, output_path)
    return {"spark": spark, "raw_count": df.count(), "clean_count": df_limpio.count()}
