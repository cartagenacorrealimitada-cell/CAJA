import sqlite3

conexion = sqlite3.connect("caja.db")
cursor = conexion.cursor()

print("=== TABLAS EN caja.db ===")
for fila in cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
):
    print("-", fila[0])

for tabla in ("movimientos", "clientes", "proveedores"):
    print()
    print(f"=== ESTRUCTURA: {tabla} ===")
    try:
        for col in cursor.execute(f"PRAGMA table_info({tabla})"):
            print(f"{col[0]:3} | {col[1]:16} | {col[2]}")
        total = cursor.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
        print(f"Registros: {total}")
    except sqlite3.Error as error:
        print("No existe aún:", error)

conexion.close()
