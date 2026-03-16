# Instrucciones finales para la entrega del examen

Este archivo recoge los comandos exactos y el checklist mínimo que debes ejecutar y entregar. Incluye cómo generar los ficheros `cleaned.parquet` y volcar resultados a Postgres, así como ejemplos de comandos para incluir en tu informe.

1) Preparar entorno (copiar/pegar en PowerShell)

```powershell
cd C:\ruta\a\Examen-Spark
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Ejecutar pipeline y generar Parquet (comando exacto)

```powershell
python -m src.main --input "C:\full\path\concesionario_sucio.csv" --output cleaned.parquet --price-policy abs > results_pyspark.txt
```

Esto hace: crea `cleaned.parquet` y guarda la salida estándar (las respuestas a las 6 consultas) en `results_pyspark.txt`.

3) Generar resultados equivalentes usando pandas (comandos exactos)

```powershell
python - <<'PY'
import pandas as pd
from src.queries_pandas import (
    gasto_total_por_cliente, cliente_menor_gasto, marca_promedio_precio,
    marca_precio_minimo_promedio, concesionario_mas_ventas, marca_mas_vendida)
df = pd.read_parquet('cleaned.parquet')
print('1) Cliente mayor gasto:', gasto_total_por_cliente(df).head(1).to_dict('records'))
print('2) Cliente menor gasto:', cliente_menor_gasto(df).to_dict('records'))
print('3) Marca precio mayor:', marca_promedio_precio(df).head(1).to_dict('records'))
print('4) Marca precio menor:', marca_precio_minimo_promedio(df).to_dict('records'))
print('5) Concesionario más ventas:', concesionario_mas_ventas(df).head(1).to_dict('records'))
print('6) Marca más vendida:', marca_mas_vendida(df).head(1).to_dict('records'))
PY > results_pandas.txt
```

4) (Opcional) Crear base y tabla en PostgreSQL

```powershell
python -m src.create_postgres_db --user postgres --password TuClave --dbname examen_db
```

5) (Opcional) Volcar `cleaned.parquet` a PostgreSQL desde pandas

```powershell
python - <<'PY'
import pandas as pd
from src.db import save_pandas_df_to_postgres
df = pd.read_parquet('cleaned.parquet')
save_pandas_df_to_postgres(df, 'postgresql+psycopg2://postgres:TuClave@localhost:5432/examen_db', 'ventas_concesionario')
PY
```

6) Qué incluir en la entrega (archivos)
- `cleaned.parquet` (o dump SQL de la tabla `ventas_concesionario`).
- `results_pyspark.txt` y `results_pandas.txt` con las salidas de las consultas.
- `README_exam.md` (este archivo) y `README.md` (documentación del proyecto).
- Un breve `report.md` explicando las transformaciones aplicadas (normalizaciones, política de precios).

7) Ejemplo de `report.md` mínimo (para copiar):

```
Transformaciones aplicadas:
- Recorte de espacios y normalización de marcas (toyota, honda, etc.).
- Normalización de concesionarios a claves: Central, Norte, Sur, Andino, Oriental.
- Conversión de `precio` a numérico y `cantidad` a entero. Política aplicada: `abs` para convertir precios negativos a su valor absoluto.

Resultados principales:
- Cliente con mayor gasto: <ver results_pyspark.txt>
- Marca más vendida: <ver results_pyspark.txt>
```

8) Comandos git sugeridos (para entregar código limpio)

```powershell
git add .
git commit -m "Entrega examen: pipeline ETL y resultados"
git archive -o examen_entrega.zip HEAD
```

9) Nota sobre reproducibilidad
- No incluyas credenciales en el repositorio. Si usas Postgres, incluye `.env.example` y describe cómo rellenar variables.
- Si el evaluador necesita reproducir, indícale los comandos de los pasos 1-3.

---

Si quieres, ejecuto ahora los comandos 2 y 3 en este entorno para generar `results_pyspark.txt` y `results_pandas.txt`. Responde Sí y lo ejecuto (esto usará el CSV incluido en el repo). 
