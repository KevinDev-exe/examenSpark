from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def gasto_total_por_cliente(df: DataFrame) -> DataFrame:
    """Suma `precio * cantidad` por cliente y devuelve ordenado descendente."""
    if "precio" in df.columns and "cantidad" in df.columns:
        total = df.withColumn("gasto", F.col("precio") * F.col("cantidad"))
    elif "precio" in df.columns:
        total = df.withColumn("gasto", F.col("precio"))
    else:
        raise ValueError("No hay columna 'precio' en el dataset")

    return (
        total.groupBy("cliente").agg(F.round(F.sum("gasto"), 2).alias("gasto_total"))
        .orderBy(F.desc("gasto_total"))
    )


def cliente_menor_gasto(df: DataFrame) -> DataFrame:
    """Devuelve cliente con menor gasto total (suma por cliente)."""
    return gasto_total_por_cliente(df).orderBy(F.asc("gasto_total")).limit(1)


def marca_promedio_precio(df: DataFrame) -> DataFrame:
    """Promedio de precios por marca."""
    if "precio" not in df.columns or "marca" not in df.columns:
        raise ValueError("Faltan columnas 'marca' o 'precio' en el dataset")
    return df.groupBy("marca").agg(F.round(F.avg("precio"), 2).alias("precio_promedio")).orderBy(F.desc("precio_promedio"))


def marca_precio_minimo_promedio(df: DataFrame) -> DataFrame:
    """Marca con menor precio promedio."""
    return marca_promedio_precio(df).orderBy(F.asc("precio_promedio")).limit(1)


def concesionario_mas_ventas(df: DataFrame) -> DataFrame:
    """Concesionario con mayor número de ventas (filas / cantidad sumada)."""
    if "concesionario" not in df.columns:
        raise ValueError("Falta la columna 'concesionario'")
    # contar ventas por fila
    por_filas = df.groupBy("concesionario").agg(F.count("concesionario").alias("num_ventas")).orderBy(F.desc("num_ventas"))
    return por_filas


def marca_mas_vendida(df: DataFrame) -> DataFrame:
    """Marca más vendida por número de unidades (`cantidad`) o por filas si no hay `cantidad`."""
    if "cantidad" in df.columns and df.schema["cantidad"].dataType.simpleString() in ("int", "bigint", "long"):
        agreg = df.groupBy("marca").agg(F.sum("cantidad").alias("unidades")).orderBy(F.desc("unidades"))
    else:
        agreg = df.groupBy("marca").agg(F.count("marca").alias("unidades")).orderBy(F.desc("unidades"))
    return agreg
