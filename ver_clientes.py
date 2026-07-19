import sqlite3

conexion = sqlite3.connect("caja.db")
cursor = conexion.cursor()

print("=== ESTRUCTURA: clientes ===")
for col in cursor.execute("PRAGMA table_info(clientes)"):
    print(f"{col[0]:3} | {col[1]:16} | {col[2]}")

print()
filas = cursor.execute(
    """
    SELECT id, nombre, ci, nit, monto_deuda, amortizacion,
           saldo_deudor, saldo_acreedor
    FROM clientes
    ORDER BY id
    """
).fetchall()

print(f"Total de clientes: {len(filas)}")
print()
if not filas:
    print("(Sin registros todavía)")
else:
    print(
        f"{'id':>4} | {'nombre':20} | {'ci':12} | {'nit':12} | "
        f"{'deuda':>10} | {'amort.':>10} | {'s.deudor':>10} | {'s.acred.':>10}"
    )
    print("-" * 110)
    for r in filas:
        print(
            f"{r[0]:4} | {str(r[1] or '')[:20]:20} | {str(r[2] or '')[:12]:12} | "
            f"{str(r[3] or '')[:12]:12} | {r[4] or 0:10.2f} | {r[5] or 0:10.2f} | "
            f"{r[6] or 0:10.2f} | {r[7] or 0:10.2f}"
        )

conexion.close()
