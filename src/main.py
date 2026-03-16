"""Runner CLI para ejecutar pipeline ETL y mostrar consultas en español."""
import argparse
from .etl import pipeline, crear_spark
from pyspark.sql import SparkSession
from .queries import (
    gasto_total_por_cliente,
    cliente_menor_gasto,
    marca_promedio_precio,
    marca_precio_minimo_promedio,
    concesionario_mas_ventas,
    marca_mas_vendida,
)
import os


def imprimir_df(df, top: int = 5):
    rows = df.limit(top).collect()
    for r in rows:
        print(tuple(r))


def main(input_path: str, output_path: str, price_policy: str = "keep"):
    spark = crear_spark()
    # Si el Parquet ya existe y no se solicita otra política de precios, lo reutilizamos.
    need_pipeline = True
    if output_path and os.path.exists(output_path) and price_policy == "keep":
        df = spark.read.parquet(output_path)
        need_pipeline = False

    if need_pipeline:
        res = pipeline(input_path, output_path, price_policy=price_policy)
        df = spark.read.parquet(output_path)
        print(f"Filas (raw -> clean): {res['raw_count']} -> {res['clean_count']}")

    print("\n1) Cliente con mayor gasto total:")
    imprimir_df(gasto_total_por_cliente(df).limit(1), top=1)

    print("\n2) Cliente con menor gasto total:")
    imprimir_df(cliente_menor_gasto(df), top=1)

    print("\n3) Marca con promedio de precio más alto:")
    imprimir_df(marca_promedio_precio(df).limit(1), top=1)

    print("\n4) Marca con promedio de precio más bajo:")
    imprimir_df(marca_precio_minimo_promedio(df), top=1)

    print("\n5) Concesionario con mayor número de ventas:")
    imprimir_df(concesionario_mas_ventas(df).limit(1), top=1)

    print("\n6) Marca más vendida:")
    imprimir_df(marca_mas_vendida(df).limit(1), top=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ETL y consultas para dataset de concesionario")
    parser.add_argument("--input", required=True, help="Ruta al CSV original (ej: concesionario_sucio.csv)")
    parser.add_argument("--output", required=False, default="cleaned.parquet", help="Ruta de salida Parquet")
    parser.add_argument("--price-policy", required=False, default="keep", choices=["keep", "abs", "drop"], help="Política para precios negativos: keep | abs | drop")
    args = parser.parse_args()
    main(args.input, args.output, price_policy=args.price_policy)
