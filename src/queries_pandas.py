"""Consultas equivalentes usando pandas DataFrame.

Estas funciones esperan un `pandas.DataFrame` con columnas:
`cliente`, `marca`, `concesionario`, `precio`, `cantidad` (opcional).
Se encargan de normalizar `precio` y `cantidad` de forma segura.
"""
import pandas as pd


def _asegurar_numericos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if 'precio' in df.columns:
        df['precio'] = (
            df['precio'].astype(str)
            .str.replace('[\$,]', '', regex=True)
            .str.replace('\s+', '', regex=True)
            .replace('', '0')
        )
        df['precio'] = pd.to_numeric(df['precio'], errors='coerce').fillna(0.0)
    if 'cantidad' in df.columns:
        df['cantidad'] = pd.to_numeric(df['cantidad'], errors='coerce').fillna(1).astype(int)
    else:
        df['cantidad'] = 1
    return df


def gasto_total_por_cliente(df: pd.DataFrame) -> pd.DataFrame:
    df = _asegurar_numericos(df)
    df['gasto'] = df['precio'] * df['cantidad']
    out = df.groupby('cliente', dropna=False)['gasto'].sum().round(2).reset_index()
    return out.sort_values('gasto', ascending=False)


def cliente_menor_gasto(df: pd.DataFrame) -> pd.DataFrame:
    return gasto_total_por_cliente(df).sort_values('gasto', ascending=True).head(1)


def marca_promedio_precio(df: pd.DataFrame) -> pd.DataFrame:
    df = _asegurar_numericos(df)
    out = df.groupby('marca', dropna=False)['precio'].mean().round(2).reset_index()
    return out.sort_values('precio', ascending=False)


def marca_precio_minimo_promedio(df: pd.DataFrame) -> pd.DataFrame:
    return marca_promedio_precio(df).sort_values('precio', ascending=True).head(1)


def concesionario_mas_ventas(df: pd.DataFrame) -> pd.DataFrame:
    # por número de filas; alternativamente sumar 'cantidad'
    if 'concesionario' not in df.columns:
        raise ValueError("Falta la columna 'concesionario' en el DataFrame")
    out = df.groupby('concesionario', dropna=False).size().reset_index(name='num_ventas')
    return out.sort_values('num_ventas', ascending=False)


def marca_mas_vendida(df: pd.DataFrame) -> pd.DataFrame:
    df = _asegurar_numericos(df)
    if 'cantidad' in df.columns:
        out = df.groupby('marca', dropna=False)['cantidad'].sum().reset_index().rename(columns={'cantidad':'unidades'})
    else:
        out = df.groupby('marca', dropna=False).size().reset_index(name='unidades')
    return out.sort_values('unidades', ascending=False)


if __name__ == '__main__':
    # breve demo si se ejecuta directamente
    import sys
    if len(sys.argv) < 2:
        print('Uso: python queries_pandas.py dataset.csv')
        sys.exit(1)
    df = pd.read_csv(sys.argv[1])
    print('Cliente mayor gasto:\n', gasto_total_por_cliente(df).head(1))
