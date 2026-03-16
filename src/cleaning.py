from typing import Dict, List
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def quitar_espacios(df: DataFrame, cols: List[str]) -> DataFrame:
    """Recorta espacios en las columnas indicadas."""
    for c in cols:
        df = df.withColumn(c, F.trim(F.col(c)))
    return df


def normalizar_marca(df: DataFrame, col: str = "marca") -> DataFrame:
    """Normaliza valores de marca usando matching por substring.

    Devuelve las marcas capitalizadas correctamente (p.ej. 'Toyota').
    """
    marcas = ["toyota", "honda", "ford", "nissan", "mazda", "renault", "kia", "chevrolet"]

    def map_marca(col_name):
        expr = F.lower(F.coalesce(F.col(col_name), F.lit("")))
        expr = F.regexp_replace(expr, "[^a-z0-9]", "")
        mapped = F.initcap(expr)
        cond = None
        for m in marcas:
            part = F.locate(m, expr) > 0
            if cond is None:
                cond = F.when(part, F.lit(m))
            else:
                cond = cond.when(part, F.lit(m))
        if cond is not None:
            mapped = cond.otherwise(mapped)
        return F.initcap(mapped)

    return df.withColumn(col, map_marca(col))


def normalizar_concesionario(df: DataFrame, col: str = "concesionario") -> DataFrame:
    """Normaliza nombres de concesionarios a un conjunto canónico.

    Estrategia: busca palabras clave en el texto (central, norte, sur, andino, oriental)
    y mapea a "Concesionario <Clave>". Mantiene capitalización.
    """
    if col not in df.columns:
        return df

    expr = F.lower(F.coalesce(F.col(col), F.lit("")))
    expr = F.regexp_replace(expr, "[^a-z0-9 ]", " ")
    expr = F.regexp_replace(expr, "\s+", " ")

    cond = (
        F.when(F.locate("central", expr) > 0, F.lit("Concesionario Central"))
        .when(F.locate("andino", expr) > 0, F.lit("Concesionario Andino"))
        .when(F.locate("norte", expr) > 0, F.lit("Concesionario Norte"))
        .when(F.locate("sur", expr) > 0, F.lit("Concesionario Sur"))
        .when(F.locate("oriental", expr) > 0, F.lit("Concesionario Oriental"))
    )
    # casos cortos como 'c. central' o 'c central' serán capturados por 'central'
    return df.withColumn(col, cond.otherwise(F.initcap(F.trim(F.col(col)))))


def eliminar_duplicados(df: DataFrame, subset: List[str] = None) -> DataFrame:
    """Elimina filas duplicadas; si subset es None usa todas las columnas."""
    if subset:
        return df.dropDuplicates(subset)
    return df.dropDuplicates()


def limpiar_dataset(df: DataFrame, price_policy: str = "keep") -> DataFrame:
    """Aplica limpieza completa al DataFrame de concesionario.

    Parámetros:
    - `price_policy`: 'keep' (por defecto), 'abs' (usar valor absoluto), 'drop' (eliminar filas con precio <= 0)

    Transformaciones realizadas:
    - Renombrado de columnas (strip)
    - Recorte de espacios en columnas de texto
    - Normalización de `marca` y `concesionario`
    - Conversión de `precio` a double y `cantidad` a entero (si existe)
    - Aplicación de `price_policy`
    - Eliminación de duplicados
    """
    for c in df.columns:
        df = df.withColumnRenamed(c, c.strip())

    # columnas de texto
    texto_cols = [c for c in df.columns if df.schema[c].dataType.simpleString() == 'string']
    df = quitar_espacios(df, texto_cols)

    if "marca" in df.columns:
        df = normalizar_marca(df, "marca")

    # normalizar concesionario
    df = normalizar_concesionario(df, "concesionario")

    # convertir precio y cantidad
    if "precio" in df.columns:
        df = df.withColumn("precio", F.regexp_replace(F.col("precio"), "[,\$]", "").cast("double"))

    if "cantidad" in df.columns:
        df = df.withColumn("cantidad", F.col("cantidad").cast("integer"))
    else:
        df = df.withColumn("cantidad", F.lit(1))

    # aplicar política de precio negativa
    if "precio" in df.columns:
        if price_policy == "abs":
            df = df.withColumn("precio", F.abs(F.col("precio")))
        elif price_policy == "drop":
            df = df.filter(F.col("precio") > 0)

    df = eliminar_duplicados(df)
    return df
