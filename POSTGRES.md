# Guardar resultados en PostgreSQL

Esta guía muestra cómo crear una base de datos PostgreSQL local, crear la tabla de ejemplo y cómo insertar los datos limpios desde PySpark o pandas.

## 1) Instalación rápida de PostgreSQL
- Windows: descargar desde https://www.postgresql.org/download/windows/
- Linux (Debian/Ubuntu): `sudo apt install postgresql postgresql-contrib`

## 2) Crear base y tabla con el script incluido

Desde la raíz del proyecto ejecuta:

```powershell
python -m src.create_postgres_db --user postgres --password Secreto123 --dbname mi_base
```

El script intentará crear la base `mi_base` (si no existe) y la tabla `ventas_concesionario` con el esquema:
- `cliente TEXT`
- `vehiculo TEXT`
- `marca TEXT`
- `anio INTEGER`
- `precio DOUBLE PRECISION`
- `concesionario TEXT`
- `cantidad INTEGER`

## 3) Insertar desde PySpark (JDBC)

Ejemplo en Python usando `src.db.save_spark_df_to_postgres`:

```python
from pyspark.sql import SparkSession
from src.etl import crear_spark
from src.db import save_spark_df_to_postgres

spark = crear_spark()
df = spark.read.parquet('cleaned.parquet')

jdbc_url = 'jdbc:postgresql://localhost:5432/mi_base'
props = {'user': 'postgres', 'password': 'Secreto123', 'driver': 'org.postgresql.Driver'}
save_spark_df_to_postgres(df, jdbc_url, table='ventas_concesionario', properties=props)
```

Notas:
- Spark necesita el driver JDBC de PostgreSQL (archivo `postgresql-<version>.jar`) disponible en el classpath de Spark. Una forma rápida es iniciar `spark-submit --jars /ruta/postgresql-42.6.0.jar` o colocar el JAR en `$SPARK_HOME/jars`.

## 4) Insertar desde pandas (SQLAlchemy)

```python
import pandas as pd
from src.db import save_pandas_df_to_postgres

df = pd.read_parquet('cleaned.parquet')  # o pd.read_csv('concesionario_sucio.csv') y limpiar con queries_pandas
engine_url = 'postgresql+psycopg2://postgres:Secreto123@localhost:5432/mi_base'
save_pandas_df_to_postgres(df, engine_url, table='ventas_concesionario')
```

## 5) Conexiones en la nube (S3, RDS)
- Si la base es RDS/Cloud, reemplaza `localhost:5432` con el endpoint y asegura reglas de red/credenciales.

## 6) Seguridad y buenas prácticas
- No committees credenciales al repositorio. Usa variables de entorno o gestores de secretos.
- Para producción usa roles con permisos mínimos y conexiones TLS.
