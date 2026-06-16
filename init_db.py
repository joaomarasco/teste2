"""
Execute UMA VEZ no Railway para criar as tabelas.
Depois pode deletar este arquivo.
"""
import db, os

SQL = open("sistema_de_doacoes.sql").read()
# Divide em statements individuais e executa cada um
import pymysql

con = pymysql.connect(
    host=os.environ["DB_HOST"],
    port=int(os.environ.get("DB_PORT", 3306)),
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    database=os.environ["DB_NAME"],
    charset="utf8mb4",
    autocommit=True,
)
with con.cursor() as cur:
    for stmt in SQL.split(";"):
        stmt = stmt.strip()
        if stmt and not stmt.startswith("--") and not stmt.startswith("/*!"):
            try:
                cur.execute(stmt)
            except Exception as e:
                print(f"[skip] {e}")
con.close()
print("Banco inicializado com sucesso!")
