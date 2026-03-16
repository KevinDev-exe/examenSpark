# Guía para presentar un examen perfecto con este proyecto

Este documento complementa el `README.md` y explica de forma explícita y reproducible qué hacer, qué líneas editar y cómo entregar resultados para un examen.

1) Preparar entorno (Windows, paso-a-paso)

```powershell
cd C:\ruta\a\Examen-Spark
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Ejecutar pipeline (comando mínimo)

```powershell
python -m src.main --input "C:\full\path\concesionario_sucio.csv" --output cleaned.parquet --price-policy abs
```

Explicación breve:
- `--input`: ruta al CSV (acepta rutas relativas o absolutas).
- `--output`: fichero Parquet limpio.
- `--price-policy`: cómo tratamos precios negativos (`keep|abs|drop`).

3) ¿Qué cambiar si tu dataset está en otra ruta? (línea exacta)

- Opción recomendada (no tocar código): pasar `--input` con la ruta completa (ver comando anterior).
- Opción alternativa (editar por defecto en el código):
  - Abre `src/main.py`.
  - Localiza la línea (aprox):

```python
parser.add_argument("--input", required=True, help="Ruta al CSV original (ej: concesionario_sucio.csv)")
```

  - Reemplázala por (ejemplo Windows):

```python
parser.add_argument("--input", required=False, default="C:\\Users\\tu_usuario\\Downloads\\mi_dataset.csv", help="Ruta al CSV original (ej: concesionario_sucio.csv)")
```

  - Guarda y ejecuta `python -m src.main` sin `--input`.

4) Cómo modificar la normalización del `concesionario` (línea exacta)

- Abre `src/cleaning.py` y busca la función `normalizar_concesionario`.
- Si necesitas mapear otra palabra clave, añade otra cláusula `.when(F.locate("mi_clave", expr) > 0, F.lit("Concesionario MiClave"))` dentro de la construcción `cond`.

Ejemplo: agregar mapeo para "central oeste":

```python
    .when(F.locate("central oeste", expr) > 0, F.lit("Concesionario Central Oeste"))
```

5) Cómo añadir o cambiar consultas (Spark y pandas)

- Spark: editar `src/queries.py`. Cada consulta es una función que recibe un DataFrame Spark.
- Pandas: editar `src/queries_pandas.py` para testar las transformaciones con `pandas` antes de pasar a Spark.

Ejemplo concreto (añadir ventas por año):

En `src/queries.py` añadir:

```python
def ventas_por_anio(df):
    return df.groupBy('anio').agg(F.count('*').alias('ventas')).orderBy(F.desc('ventas'))
```

En `src/main.py` importar y llamar `ventas_por_anio(df)` dentro de la sección que imprime consultas.

6) Guardar en PostgreSQL — pasos exactos y variables

- Crear base y tabla (ejemplo):

```powershell
python -m src.create_postgres_db --user postgres --password TuClave --dbname examen_db
```

- Insertar desde pandas (ejemplo exacto):

```python
import pandas as pd
from src.db import save_pandas_df_to_postgres
df = pd.read_parquet('cleaned.parquet')
save_pandas_df_to_postgres(df, 'postgresql+psycopg2://postgres:TuClave@localhost:5432/examen_db', 'ventas_concesionario')
```

7) Scraping y datasets remotos

- Si el dataset está en una web pública, busca primero enlaces directos a CSV/JSON.
- Si necesitas scrapear, sigue `SCRAPING.md` y usa `src/scraper_example.py` (respeta `robots.txt`, usa `time.sleep()` entre peticiones y `DOWNLOAD_DELAY` en Scrapy).

8) Entrega recomendada para el examen (qué subir)

- `cleaned.parquet` o un dump SQL con la tabla `ventas_concesionario`.
- `README_exam.md` (breve) con comandos exactos ejecutados y políticas aplicadas.
- Código fuente (ya en el repositorio), mostrando cualquier cambio realizado con un commit.

9) Checklist para corregir a última hora

- Verificar columnas esperadas en `cleaned.parquet` con `df.printSchema()`.
- Ejecutar las 6 consultas y guardar resultados en `results.txt` (puedes redirigir output de `python -m src.main`).

10) Recursos rápidos (líneas a cambiar si algo no funciona)

- Cambiar separador CSV en `src/etl.py` (línea con `csv(path)`): añade `.option("sep",";")` si tu CSV usa `;`.
- Cambiar nombres de columna en `src/cleaning.py` si tu CSV usa otros nombres (buscar usos de `precio`, `marca`, `concesionario`, `cliente`).

---

Si quieres, aplico ahora:
- A) Crear `README_exam.md` con los comandos exactos que uses en tu entrega, o
- B) Ejecutar el pipeline aquí con `--price-policy abs` y volcar resultados a `results_pyspark.txt` y `results_pandas.txt`.
