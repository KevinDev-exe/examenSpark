# Proyecto ETL con PySpark — Examen

Este repositorio contiene un pipeline ETL modular en PySpark diseñado para limpiar, normalizar y analizar un dataset de concesionarios (por ejemplo, `concesionario_sucio.csv`). El objetivo de este README es que puedas:

- Instalar un entorno virtual y dependencias.
- Entender qué hace cada parte del código y cómo modificarla.
- Cargar cualquier dataset compatible y adaptar las consultas.

Contenido del README:
- Requisitos e instalación
- Cómo ejecutar el pipeline
- Estructura del proyecto y descripción de archivos
- Explicación del flujo ETL
- Cómo importar y explorar tu dataset
- Cómo modificar reglas de limpieza
- Cómo modificar o añadir consultas
- Notas útiles para el examen

## Requisitos e instalación

1) Crear y activar un entorno virtual (Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1    # PowerShell
# o .\.venv\Scripts\activate.bat para cmd
```

2) Instalar dependencias:

```powershell
pip install -r requirements.txt
```

Nota: `requirements.txt` contiene `pyspark`. Si usas otra versión de Spark en tu entorno (por ejemplo, cluster), instala la versión adecuada.

## Ejecutar el pipeline

Desde la raíz del proyecto (`Examen-Spark`) ejecuta:

```powershell
python -m src.main --input concesionario_sucio.csv --output cleaned.parquet
```

Opciones útiles:
- `--input`: ruta al CSV de entrada.
- `--output`: ruta de salida Parquet (por defecto `cleaned.parquet`).

El `main` hará lo siguiente: si `--output` ya existe cargará el Parquet; si no existe, ejecutará el pipeline para limpiar y guardar los datos. Luego imprime en consola las respuestas a las consultas implementadas.

### Política de precios negativos

El pipeline ahora soporta la opción `--price-policy` al ejecutar `src.main` con las siguientes opciones:

- `keep` (por defecto): no modifica los precios negativos.
- `abs`: convierte `precio` a su valor absoluto (`abs(precio)`).
- `drop`: elimina filas con `precio <= 0`.

Ejemplo:

```powershell
python -m src.main --input concesionario_sucio.csv --output cleaned.parquet --price-policy abs
```

Si el archivo Parquet de salida ya existe y `--price-policy` es distinto de `keep`, el pipeline se volverá a ejecutar para aplicar la nueva política.

### Dónde ajustar la normalización de `concesionario`

La normalización de `concesionario` está implementada en `src/cleaning.py` en la función `normalizar_concesionario()` y mapea por keywords como `central`, `norte`, `sur`, `andino`, `oriental`.

Para adaptar o añadir reglas, edita `normalizar_concesionario()` en `src/cleaning.py`.


## Estructura del proyecto

- [src/etl.py](src/etl.py#L1): crea la SparkSession, carga CSV, guarda parquet y expone `pipeline()`.
- [src/cleaning.py](src/cleaning.py#L1): reglas de limpieza y normalización (marcas, espacios, duplicados, conversión de tipos).
- [src/queries.py](src/queries.py#L1): consultas analíticas que responden las preguntas del examen.
- [src/main.py](src/main.py#L1): runner/CLI que ejecuta el pipeline y muestra resultados.
- [concesionario_sucio.csv](concesionario_sucio.csv): ejemplo de dataset sucio incluido.
- [requirements.txt](requirements.txt#L1): dependencias.

Revisa esos ficheros para comprender la implementación.

## Explicación del flujo ETL (qué hace el código)

1) Carga (Extract):
	- `etl.cargar_csv()` usa `spark.read.csv(...)` con `header=True` e `inferSchema=True` para levantar el CSV.

2) Transformación (Transform):
	- `cleaning.limpiar_dataset()` aplica varias transformaciones:
	  - Renombra columnas removiendo espacios.
	  - Recorta espacios en columnas de texto.
	  - Normaliza `marca` usando `normalizar_marca()` (map por substring a una lista de marcas conocidas).
	  - Convierte `precio` a `double` (quita comas y símbolos) y `cantidad` a entero. Si no existe `cantidad`, añade `cantidad=1`.
	  - Elimina duplicados con `dropDuplicates()`.

	- `queries.py` contiene las funciones que ejecutan agregaciones sobre el DataFrame limpio (gasto por cliente, promedio por marca, concesionario con más ventas, etc.).

3) Carga (Load):
	- El DataFrame limpio se guarda con `guardar_parquet()` en formato Parquet (modo `overwrite`).

## Cómo importar y explorar un nuevo dataset

Si tienes otro CSV con columnas distintas, sigue estos pasos:

1) Abrir el CSV en un editor o Excel y comprobar encabezados (primer línea).
2) Revisa que existan (o puedas derivar) estas columnas mínimas:
	- `cliente` (string)
	- `marca` (string)
	- `concesionario` (string)
	- `precio` (numérico o string con símbolos)
	- `cantidad` (opcional, entero)

3) Si tus columnas tienen nombres distintos (por ejemplo `dealer` en vez de `concesionario`), hay dos formas:
	- Renombrar columnas en el CSV antes de ejecutar.
	- Modificar `src/cleaning.py` en `limpiar_dataset()` para adaptar los nombres: busca dónde se usan `precio`, `marca`, `concesionario`, `cliente` y actualízalos.

4) Si el separador no es coma (por ejemplo `;`), pasa `--sep ";"` (implementable) o modifica `cargar_csv()` en [src/etl.py](src/etl.py#L1) para usar el separador correcto.

## Cómo fue construido el dataset de ejemplo

El CSV `concesionario_sucio.csv` contiene datos simulados con problemas típicos:
- Valores de `marca` escritos con errores tipográficos (`Hnda`, `TOYOTA`, `Toyta`).
- Variaciones en el nombre de `concesionario` (`Consesionario Central`, `C. Central`, `consesionario central`).
- Precios con signos o negativos que pueden indicar devoluciones o errores.
- Filas duplicadas y formatos inconsistentes de mayúsculas/minúsculas.

El pipeline intenta resolver la mayoría de estas inconsistencias automáticamente, pero debes revisar las reglas si tu dataset tiene otros patrones de error.

## Cómo modificar reglas de limpieza

1) Normalización de `marca`:
	- Archivo: [src/cleaning.py](src/cleaning.py#L1).
	- Función a editar: `normalizar_marca(df, col='marca')`.
	- Para añadir una marca nueva, edita la lista `marcas = [...]` y/o añade reglas específicas por substring.

2) Normalización de `concesionario`:
	- Actualmente no se normaliza exhaustivamente. Para agregar normalización, añade una función similar a `normalizar_marca()` que mapée las variantes a valores canónicos (ej. "Concesionario Central").
	- Insertar en `limpiar_dataset()` después de la normalización de texto.

3) Reglas sobre `precio`:
	- Por defecto el pipeline convierte cadenas que contienen `,` o `$` y castea a `double`.
	- Si los valores negativos son errores y quieres convertir a positivo: modifica `limpiar_dataset()` y aplica `F.abs(F.col('precio'))` o filtra `df = df.filter(F.col('precio') > 0)` según prefieras.

4) Detección y eliminación de duplicados:
	- `eliminar_duplicados(df, subset=None)` usa `dropDuplicates()` en todas las columnas.
	- Para eliminar duplicados basados en subset, llama a `eliminar_duplicados(df, subset=['cliente','vehiculo','anio'])`.

## Cómo modificar o añadir consultas

Las consultas están en [src/queries.py](src/queries.py#L1). Cada función recibe un DataFrame limpio y devuelve otro DataFrame con el resultado.

- Para cambiar la definición de "cliente con mayor gasto": edita `gasto_total_por_cliente(df)`.
- Para añadir una nueva consulta (por ejemplo, ventas por año): crea una función nueva que haga `df.groupBy('anio').agg(...)` y luego llámala desde `src/main.py` para imprimir su resultado.

Ejemplo rápido: añadir consulta `ventas_por_anio`:

1) En `src/queries.py` añadir:

```python
def ventas_por_anio(df):
	 return df.groupBy('anio').agg(F.count('*').alias('ventas')).orderBy(F.desc('ventas'))
```

2) En `src/main.py` importar y llamar `ventas_por_anio(df)` y usar `imprimir_df()`.

## Comportamiento esperado en examen

- Abre el CSV y confirma nombres de columnas.
- Ejecuta el pipeline y revisa `cleaned.parquet` cargándolo en PySpark o con `pandas` via `pyarrow` si lo prefieres.
- Si los resultados no coinciden con lo esperado (por ejemplo, marcas que no se reconocen), ajusta la lista de `marcas` en `normalizar_marca()` o añade reglas adicionales.

## Consejos de debugging y verificación rápida

- Para inspeccionar rápidamente el DataFrame limpio en un REPL de Python:

```python
from pyspark.sql import SparkSession
spark = SparkSession.builder.getOrCreate()
df = spark.read.parquet('cleaned.parquet')
df.printSchema()
df.show(10, truncate=False)
```

- Para ver si hay marcas desconocidas:

```python
df.select('marca').distinct().show(truncate=False)
```

## Rutas y dónde se consume el dataset

- `--input`: acepta rutas relativas o absolutas (ej: `data/mi.csv` o `C:\datos\mi.csv`). Pasa la ruta completa si el archivo está fuera de la carpeta del proyecto.
- `--output`: ruta destino para el Parquet. Si indicas una carpeta o ruta absoluta, el pipeline la usará tal cual.
- Internamente el pipeline carga el CSV con `etl.cargar_csv()` y guarda el Parquet con `etl.guardar_parquet()`. `src/main.py` carga el Parquet si ya existe, o ejecuta el pipeline en caso contrario.

Ejemplos:

```powershell
python -m src.main --input C:\Users\nicolas\Downloads\datos.csv --output C:\tmp\cleaned.parquet
```

Si el dataset está en una ruta de red o almacenamiento en la nube (S3, Azure Blob), adapta `etl.cargar_csv()` para usar URIs compatibles (p.ej., `s3://bucket/path.csv`) y configura las credenciales de Spark/Hadoop apropiadas.

## Importar dataset desde la web y scraping

- Si el dataset está en una web pública, lo ideal es buscar primero un enlace directo a `CSV` o `JSON`.
- Si no existe, puedes usar `src/scraper_example.py` para descargar archivos respetando `robots.txt` y aplicando retrasos. Para scraping más robusto, revisa [SCRAPING.md](SCRAPING.md#L1).

## Consultas con pandas

Además de las implementaciones en PySpark (`src/queries.py`), se incluyen consultas equivalentes usando `pandas` en [src/queries_pandas.py](src/queries_pandas.py#L1). Esto es útil para:

- Hacer pruebas rápidas en local sin levantar Spark.
- Probar y depurar la lógica de agregación antes de traducirla a Spark.

Ejemplo usando pandas:

```python
import pandas as pd
from src.queries_pandas import gasto_total_por_cliente
df = pd.read_csv('concesionario_sucio.csv')
print(gasto_total_por_cliente(df).head())
```

## Siguientes pasos recomendados

- ¿Quieres que ejecute el pipeline aquí y muestre las salidas de PySpark y pandas con tu CSV? (Puedo correrlo y pegar los resultados.)
- ¿Deseas que añada una función de normalización automática para `concesionario` y una regla para tratar precios negativos? Puedo implementarlo y ejecutar pruebas.

## Guardar en base de datos SQL (PostgreSQL)

Se añadió un ejemplo para guardar los datos limpios en PostgreSQL.

- Guía detallada: [POSTGRES.md](POSTGRES.md#L1)
- Script para crear base y tabla de ejemplo: `src/create_postgres_db.py`
- Funciones para persistir datos: `src/db.py`

Ejemplo rápido:

```powershell
python -m src.create_postgres_db --user postgres --password Secreto123 --dbname mi_base
python -m src.main --input concesionario_sucio.csv --output cleaned.parquet --price-policy abs
```

Luego usar `src/db.py` para insertar desde PySpark o `pandas` (vea `POSTGRES.md` para ejemplos).

## FAQs rápidas

- P: ¿Qué hago si mi CSV tiene columnas extra? R: No pasa nada; el pipeline ignorará columnas que no se usan en consultas, pero puedes adaptarlas si quieres agregarlas a las consultas.
- P: ¿Cómo incorporo un dataset con otro idioma o codificación? R: Asegúrate de abrirlo con el encoding correcto y, si es necesario, preprocesarlo para normalizar caracteres acentuados. Spark maneja UTF-8 por defecto.

## Resumen

Este README pretende darte todo lo necesario para instalar, ejecutar, entender y modificar el pipeline ETL para el examen. Si quieres, puedo:

- Ejecutar el pipeline aquí y mostrar los resultados.
- Añadir normalización de `concesionario` automática.
- Implementar reglas para tratar precios negativos (ej: tomar absoluto o filtrar).

Indica cuál prefieres y lo hago.
