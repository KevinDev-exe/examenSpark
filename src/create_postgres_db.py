"""Script para crear la base de datos y la tabla de ejemplo en PostgreSQL.

Uso:
  python -m src.create_postgres_db --host localhost --port 5432 --user postgres --password secret --dbname mi_base

El script conectará a la base de datos `postgres` (si es necesario) y creará `mi_base` y una tabla `ventas_concesionario`.
"""
import argparse
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


CREATE_DB_SQL = """
CREATE DATABASE {dbname};
"""

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS ventas_concesionario (
    cliente TEXT,
    vehiculo TEXT,
    marca TEXT,
    anio INTEGER,
    precio DOUBLE PRECISION,
    concesionario TEXT,
    cantidad INTEGER
);
"""


def crear_base_y_tabla(host, port, user, password, dbname):
    # Conectar a la BD 'postgres' para crear la nueva base si no existe
    conn = psycopg2.connect(host=host, port=port, user=user, password=password, dbname='postgres')
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    # crear DB si no existe
    try:
        cur.execute(f"SELECT 1 FROM pg_database WHERE datname='{dbname}'")
        exists = cur.fetchone()
        if not exists:
            cur.execute(CREATE_DB_SQL.format(dbname=dbname))
            print(f"Base de datos '{dbname}' creada.")
        else:
            print(f"Base de datos '{dbname}' ya existe.")
    finally:
        cur.close()
        conn.close()

    # conectar a la nueva base y crear tabla
    conn2 = psycopg2.connect(host=host, port=port, user=user, password=password, dbname=dbname)
    cur2 = conn2.cursor()
    try:
        cur2.execute(CREATE_TABLE_SQL)
        conn2.commit()
        print("Tabla 'ventas_concesionario' creada o ya existe.")
    finally:
        cur2.close()
        conn2.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='localhost')
    parser.add_argument('--port', type=int, default=5432)
    parser.add_argument('--user', required=True)
    parser.add_argument('--password', required=True)
    parser.add_argument('--dbname', required=True)
    args = parser.parse_args()
    crear_base_y_tabla(args.host, args.port, args.user, args.password, args.dbname)
