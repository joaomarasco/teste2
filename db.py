
import os
import pymysql
from pymysql.cursors import DictCursor


DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "sistema_de_doacoes"),
    "charset": "utf8mb4",
}


def get_connection():
    """Abre uma nova conexao com o banco, retornando linhas como dicionarios."""
    return pymysql.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=DictCursor,
        autocommit=False,
    )


def consultar(sql, params=None):
    """Executa um SELECT e retorna todas as linhas (lista de dicts)."""
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()
    finally:
        con.close()


def consultar_um(sql, params=None):
    """Executa um SELECT e retorna apenas a primeira linha (ou None)."""
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()
    finally:
        con.close()


def executar(sql, params=None):
    """Executa um INSERT/UPDATE/DELETE com commit. Retorna o lastrowid."""
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute(sql, params or ())
            con.commit()
            return cur.lastrowid
    finally:
        con.close()
