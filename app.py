import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime

ventana = tk.Tk()
ventana.title("CAJA DANTE")
ventana.geometry("480x580")
ventana.configure(bg="#E3F2FD")

# Paleta de colores — azul a celeste
AZUL_OSCURO = "#0B1F4A"
AZUL = "#1565C0"
AZUL_MEDIO = "#1E88E5"
CELESTE = "#4FC3F7"
CELESTE_CLARO = "#B3E5FC"
FONDO = "#E3F2FD"
TARJETA = "#FFFFFF"
TEXTO_OSCURO = "#0B1F4A"
TEXTO_SUAVE = "#547793"
CELESTE_FUERTE = "#0288D1"

saldo = 0

conexion = sqlite3.connect("caja.db")
cursor = conexion.cursor()
cursor.execute("PRAGMA table_info(movimientos)")
columnas = [columna[1] for columna in cursor.fetchall()]
if "hora" not in columnas:
    cursor.execute("DROP TABLE IF EXISTS movimientos")
    columnas = []
cursor.execute("""
    CREATE TABLE IF NOT EXISTS movimientos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT,
        hora TEXT,
        tipo TEXT,
        monto REAL,
        saldo REAL,
        nombre_entrega TEXT,
        ci_entrega TEXT,
        nombre_recibe TEXT,
        ci_recibe TEXT
    )
""")
cursor.execute("PRAGMA table_info(movimientos)")
columnas = [columna[1] for columna in cursor.fetchall()]
for nombre_columna, tipo_columna in [
    ("nombre_entrega", "TEXT"),
    ("ci_entrega", "TEXT"),
    ("nombre_recibe", "TEXT"),
    ("ci_recibe", "TEXT"),
]:
    if nombre_columna not in columnas:
        cursor.execute(
            f"ALTER TABLE movimientos ADD COLUMN {nombre_columna} {tipo_columna}"
        )

cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        ci TEXT UNIQUE,
        nit TEXT,
        monto_deuda REAL DEFAULT 0,
        amortizacion REAL DEFAULT 0,
        saldo_deudor REAL DEFAULT 0,
        saldo_acreedor REAL DEFAULT 0
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS proveedores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        ci TEXT UNIQUE,
        nit TEXT,
        monto_deuda REAL DEFAULT 0,
        amortizacion REAL DEFAULT 0,
        saldo_deudor REAL DEFAULT 0,
        saldo_acreedor REAL DEFAULT 0
    )
""")
conexion.commit()


def hex_a_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def crear_imagen_degradado(ancho, alto, color1, color2):
    imagen = tk.PhotoImage(width=ancho, height=alto)
    r1, g1, b1 = hex_a_rgb(color1)
    r2, g2, b2 = hex_a_rgb(color2)
    for y in range(alto):
        t = y / max(alto - 1, 1)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        color = f"#{r:02x}{g:02x}{b:02x}"
        imagen.put(color, to=(0, y, ancho, y + 1))
    return imagen


def estilo_boton(parent, texto, comando, color_bg, ancho=15):
    return tk.Button(
        parent,
        text=texto,
        command=comando,
        width=ancho,
        bg=color_bg,
        fg="white",
        font=("Segoe UI", 11, "bold"),
        relief="flat",
        cursor="hand2",
        activebackground=CELESTE,
        activeforeground="white",
        bd=0,
        padx=8,
        pady=8,
    )


def estilo_etiqueta(parent, texto, **kwargs):
    opciones = {
        "text": texto,
        "bg": FONDO,
        "fg": TEXTO_OSCURO,
        "font": ("Segoe UI", 10),
    }
    opciones.update(kwargs)
    return tk.Label(parent, **opciones)


def formato_monto(valor):
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def actualizar_saldo():
    texto_saldo = f"Bs {formato_monto(saldo)}"
    etiqueta_saldo.config(text=texto_saldo)


def cargar_saldo_inicial():
    global saldo
    cursor.execute("SELECT saldo FROM movimientos ORDER BY id DESC LIMIT 1")
    fila = cursor.fetchone()
    if fila is not None:
        saldo = fila[0]


def registrar_movimiento(
    tipo, monto, nombre_entrega, ci_entrega, nombre_recibe, ci_recibe
):
    ahora = datetime.now()
    fecha = ahora.strftime("%d/%m/%Y")
    hora = ahora.strftime("%H:%M")
    cursor.execute(
        """
        INSERT INTO movimientos (
            fecha, hora, tipo, monto, saldo,
            nombre_entrega, ci_entrega, nombre_recibe, ci_recibe
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            fecha,
            hora,
            tipo,
            monto,
            saldo,
            nombre_entrega,
            ci_entrega,
            nombre_recibe,
            ci_recibe,
        ),
    )
    conexion.commit()


def pedir_ingreso():
    dialogo = tk.Toplevel(ventana)
    dialogo.title("Ingreso")
    dialogo.geometry("420x480")
    dialogo.configure(bg=FONDO)
    dialogo.grab_set()

    estilo_etiqueta(
        dialogo,
        "INGRESO",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco = tk.Frame(dialogo, bg=FONDO)
    marco.pack(padx=20, fill="x")

    campos = {}
    etiquetas = [
        ("monto", "Monto:"),
        ("nombre_entrega", "Nombre quien ENTREGA:"),
        ("ci_entrega", "CI quien ENTREGA:"),
        ("nombre_recibe", "Nombre quien RECIBE:"),
        ("ci_recibe", "CI quien RECIBE:"),
    ]

    for i, (clave, texto) in enumerate(etiquetas):
        estilo_etiqueta(marco, texto, anchor="w").grid(
            row=i, column=0, sticky="w", pady=6
        )
        entrada = tk.Entry(
            marco,
            width=28,
            highlightthickness=1,
            highlightcolor=CELESTE,
            highlightbackground=CELESTE_CLARO,
            relief="solid",
            bd=1,
        )
        entrada.grid(row=i, column=1, pady=6, padx=8)
        campos[clave] = entrada

    estilo_boton(
        dialogo,
        "NUEVA PERSONA",
        mostrar_formulario_cliente,
        AZUL_MEDIO,
        ancho=20,
    ).pack(pady=12)

    def confirmar_ingreso():
        global saldo

        try:
            monto = float(campos["monto"].get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror(
                "Dato inválido",
                "Ingrese un monto válido.",
                parent=dialogo
            )
            return

        if monto <= 0:
            messagebox.showerror(
                "Dato inválido",
                "El monto debe ser mayor que 0.",
                parent=dialogo
            )
            return

        nombre_entrega = campos["nombre_entrega"].get().strip()
        ci_entrega = campos["ci_entrega"].get().strip()
        nombre_recibe = campos["nombre_recibe"].get().strip()
        ci_recibe = campos["ci_recibe"].get().strip()

        if not nombre_entrega or not ci_entrega or not nombre_recibe or not ci_recibe:
            messagebox.showerror(
                "Datos incompletos",
                "Complete nombre y cédula de quien entrega y quien recibe.",
                parent=dialogo
            )
            return

        saldo += monto
        actualizar_saldo()
        registrar_movimiento(
            "Ingreso",
            monto,
            nombre_entrega,
            ci_entrega,
            nombre_recibe,
            ci_recibe,
        )
        dialogo.destroy()

    estilo_boton(
        dialogo,
        "Confirmar Ingreso",
        confirmar_ingreso,
        CELESTE,
        ancho=18,
    ).pack(pady=8)

    estilo_boton(
        dialogo,
        "Cancelar",
        dialogo.destroy,
        TEXTO_SUAVE,
        ancho=18,
    ).pack(pady=4)


def pedir_egreso():
    dialogo = tk.Toplevel(ventana)
    dialogo.title("Egreso")
    dialogo.geometry("420x480")
    dialogo.configure(bg=FONDO)
    dialogo.grab_set()

    estilo_etiqueta(
        dialogo,
        "EGRESO",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco = tk.Frame(dialogo, bg=FONDO)
    marco.pack(padx=20, fill="x")

    campos = {}
    etiquetas = [
        ("monto", "Monto:"),
        ("nombre_entrega", "Nombre quien ENTREGA:"),
        ("ci_entrega", "CI quien ENTREGA:"),
        ("nombre_recibe", "Nombre quien RECIBE:"),
        ("ci_recibe", "CI quien RECIBE:"),
    ]

    for i, (clave, texto) in enumerate(etiquetas):
        estilo_etiqueta(marco, texto, anchor="w").grid(
            row=i, column=0, sticky="w", pady=6
        )
        entrada = tk.Entry(
            marco,
            width=28,
            highlightthickness=1,
            highlightcolor=CELESTE,
            highlightbackground=CELESTE_CLARO,
            relief="solid",
            bd=1,
        )
        entrada.grid(row=i, column=1, pady=6, padx=8)
        campos[clave] = entrada

    estilo_boton(
        dialogo,
        "NUEVO PROVEEDOR",
        mostrar_formulario_proveedor,
        AZUL,
        ancho=20,
    ).pack(pady=12)

    def confirmar_egreso():
        global saldo

        try:
            monto = float(campos["monto"].get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror(
                "Dato inválido",
                "Ingrese un monto válido.",
                parent=dialogo
            )
            return

        if monto <= 0:
            messagebox.showerror(
                "Dato inválido",
                "El monto debe ser mayor que 0.",
                parent=dialogo
            )
            return

        if monto > saldo:
            messagebox.showerror(
                "Saldo insuficiente",
                "No puedes retirar más dinero del disponible.",
                parent=dialogo
            )
            return

        nombre_entrega = campos["nombre_entrega"].get().strip()
        ci_entrega = campos["ci_entrega"].get().strip()
        nombre_recibe = campos["nombre_recibe"].get().strip()
        ci_recibe = campos["ci_recibe"].get().strip()

        if not nombre_entrega or not ci_entrega or not nombre_recibe or not ci_recibe:
            messagebox.showerror(
                "Datos incompletos",
                "Complete nombre y cédula de quien entrega y quien recibe.",
                parent=dialogo
            )
            return

        saldo -= monto
        actualizar_saldo()
        registrar_movimiento(
            "Egreso",
            monto,
            nombre_entrega,
            ci_entrega,
            nombre_recibe,
            ci_recibe,
        )
        dialogo.destroy()

    estilo_boton(
        dialogo,
        "Confirmar Egreso",
        confirmar_egreso,
        AZUL_OSCURO,
        ancho=18,
    ).pack(pady=8)

    estilo_boton(
        dialogo,
        "Cancelar",
        dialogo.destroy,
        TEXTO_SUAVE,
        ancho=18,
    ).pack(pady=4)


def mostrar_extracto():
    extracto = tk.Toplevel(ventana)
    extracto.title("Extracto de Movimientos")
    extracto.geometry("1100x460")
    extracto.configure(bg=FONDO)

    estilo_etiqueta(
        extracto,
        "EXTRACTO DE MOVIMIENTOS",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco_tabla = tk.Frame(extracto, bg=FONDO)
    marco_tabla.pack(fill="both", expand=True, padx=15)

    columnas_tabla = (
        "nro",
        "fecha",
        "hora",
        "tipo",
        "monto",
        "saldo",
        "entrega",
        "ci_ent",
        "recibe",
        "ci_rec",
    )
    tabla = ttk.Treeview(
        marco_tabla,
        columns=columnas_tabla,
        show="headings",
        height=12
    )

    encabezados = {
        "nro": "Nº",
        "fecha": "Fecha",
        "hora": "Hora",
        "tipo": "Tipo",
        "monto": "Monto",
        "saldo": "Saldo",
        "entrega": "Entrega",
        "ci_ent": "CI Entrega",
        "recibe": "Recibe",
        "ci_rec": "CI Recibe",
    }
    anchos = {
        "nro": 40,
        "fecha": 90,
        "hora": 60,
        "tipo": 70,
        "monto": 90,
        "saldo": 90,
        "entrega": 120,
        "ci_ent": 90,
        "recibe": 120,
        "ci_rec": 90,
    }
    alineaciones = {
        "nro": "center",
        "fecha": "center",
        "hora": "center",
        "tipo": "center",
        "monto": "e",
        "saldo": "e",
        "entrega": "w",
        "ci_ent": "center",
        "recibe": "w",
        "ci_rec": "center",
    }

    estilo = ttk.Style()
    estilo.configure(
        "Extracto.Treeview",
        font=("Consolas", 10),
        rowheight=24
    )
    estilo.configure(
        "Extracto.Treeview.Heading",
        font=("Segoe UI", 10, "bold")
    )
    tabla.configure(style="Extracto.Treeview")

    for columna in columnas_tabla:
        tabla.heading(columna, text=encabezados[columna])
        tabla.column(
            columna,
            width=anchos[columna],
            anchor=alineaciones[columna]
        )

    tabla.tag_configure("Ingreso", foreground=CELESTE_FUERTE)
    tabla.tag_configure("Egreso", foreground=AZUL_OSCURO)

    barra_y = ttk.Scrollbar(marco_tabla, orient="vertical", command=tabla.yview)
    barra_x = ttk.Scrollbar(marco_tabla, orient="horizontal", command=tabla.xview)
    tabla.configure(yscrollcommand=barra_y.set, xscrollcommand=barra_x.set)
    tabla.grid(row=0, column=0, sticky="nsew")
    barra_y.grid(row=0, column=1, sticky="ns")
    barra_x.grid(row=1, column=0, sticky="ew")
    marco_tabla.grid_rowconfigure(0, weight=1)
    marco_tabla.grid_columnconfigure(0, weight=1)

    cursor.execute(
        """
        SELECT id, fecha, hora, tipo, monto, saldo,
               nombre_entrega, ci_entrega, nombre_recibe, ci_recibe
        FROM movimientos
        ORDER BY id
        """
    )
    filas = cursor.fetchall()

    total_ingresos = 0.0
    total_egresos = 0.0

    for fila in filas:
        (
            nro,
            fecha,
            hora,
            tipo,
            monto,
            saldo_fila,
            nombre_entrega,
            ci_entrega,
            nombre_recibe,
            ci_recibe,
        ) = fila
        etiqueta_fila = tipo if tipo in ("Ingreso", "Egreso") else ""
        tabla.insert(
            "",
            "end",
            values=(
                nro,
                fecha,
                hora,
                tipo,
                formato_monto(monto),
                formato_monto(saldo_fila),
                nombre_entrega or "",
                ci_entrega or "",
                nombre_recibe or "",
                ci_recibe or "",
            ),
            tags=(etiqueta_fila,),
        )
        if tipo == "Ingreso":
            total_ingresos += monto
        elif tipo == "Egreso":
            total_egresos += monto

    marco_totales = tk.Frame(extracto, bg=FONDO)
    marco_totales.pack(pady=10)

    estilo_etiqueta(
        marco_totales,
        f"Ingresos : Bs {formato_monto(total_ingresos)}",
        font=("Segoe UI", 11),
        fg=CELESTE_FUERTE,
        anchor="w",
    ).pack(anchor="w")
    estilo_etiqueta(
        marco_totales,
        f"Egresos  : Bs {formato_monto(total_egresos)}",
        font=("Segoe UI", 11),
        fg=AZUL_OSCURO,
        anchor="w",
    ).pack(anchor="w")
    estilo_etiqueta(
        marco_totales,
        f"Saldo    : Bs {formato_monto(saldo)}",
        font=("Segoe UI", 11, "bold"),
        fg=TEXTO_OSCURO,
        anchor="w",
    ).pack(anchor="w")

    estilo_boton(
        extracto,
        "Cerrar",
        extracto.destroy,
        TEXTO_SUAVE,
        ancho=12,
    ).pack(pady=10)


def mostrar_formulario_cliente():
    formulario = tk.Toplevel(ventana)
    formulario.title("Nueva Persona")
    formulario.geometry("420x420")
    formulario.configure(bg=FONDO)
    formulario.grab_set()

    estilo_etiqueta(
        formulario,
        "NUEVA PERSONA / CLIENTE",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco = tk.Frame(formulario, bg=FONDO)
    marco.pack(padx=20, pady=5, fill="x")

    campos = {}
    etiquetas = [
        ("nombre", "Nombre:"),
        ("ci", "Cédula (CI):"),
        ("nit", "NIT:"),
        ("monto_deuda", "Monto de la deuda:"),
        ("amortizacion", "Amortización:"),
    ]

    for i, (clave, texto) in enumerate(etiquetas):
        estilo_etiqueta(marco, texto, anchor="w").grid(
            row=i, column=0, sticky="w", pady=6
        )
        entrada = tk.Entry(
            marco,
            width=30,
            highlightthickness=1,
            highlightcolor=CELESTE,
            highlightbackground=CELESTE_CLARO,
            relief="solid",
            bd=1,
        )
        entrada.grid(row=i, column=1, pady=6, padx=8)
        campos[clave] = entrada

    def guardar_cliente():
        nombre = campos["nombre"].get().strip()
        ci = campos["ci"].get().strip()
        nit = campos["nit"].get().strip()

        if not nombre or not ci:
            messagebox.showerror(
                "Datos incompletos",
                "Nombre y Cédula son obligatorios.",
                parent=formulario
            )
            return

        try:
            monto_deuda = float(campos["monto_deuda"].get().strip() or "0")
            amortizacion = float(campos["amortizacion"].get().strip() or "0")
        except ValueError:
            messagebox.showerror(
                "Dato inválido",
                "Monto de deuda y amortización deben ser números.",
                parent=formulario
            )
            return

        diferencia = monto_deuda - amortizacion
        if diferencia >= 0:
            saldo_deudor = diferencia
            saldo_acreedor = 0.0
        else:
            saldo_deudor = 0.0
            saldo_acreedor = abs(diferencia)

        try:
            cursor.execute(
                """
                INSERT INTO clientes (
                    nombre, ci, nit, monto_deuda, amortizacion,
                    saldo_deudor, saldo_acreedor
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    nombre,
                    ci,
                    nit,
                    monto_deuda,
                    amortizacion,
                    saldo_deudor,
                    saldo_acreedor,
                ),
            )
            conexion.commit()
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "CI duplicada",
                "Ya existe un cliente con esa cédula.",
                parent=formulario
            )
            return

        messagebox.showinfo(
            "Guardado",
            f"Cliente {nombre} registrado.\n"
            f"Saldo deudor: Bs {formato_monto(saldo_deudor)}\n"
            f"Saldo acreedor: Bs {formato_monto(saldo_acreedor)}",
            parent=formulario
        )
        formulario.destroy()
        actualizar_lista_clientes()

    estilo_boton(
        formulario,
        "Guardar",
        guardar_cliente,
        AZUL_MEDIO,
        ancho=14,
    ).pack(pady=12)

    estilo_boton(
        formulario,
        "Cancelar",
        formulario.destroy,
        TEXTO_SUAVE,
        ancho=14,
    ).pack()


def mostrar_formulario_proveedor():
    formulario = tk.Toplevel(ventana)
    formulario.title("Nuevo Proveedor")
    formulario.geometry("420x420")
    formulario.configure(bg=FONDO)
    formulario.grab_set()

    estilo_etiqueta(
        formulario,
        "NUEVO PROVEEDOR",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco = tk.Frame(formulario, bg=FONDO)
    marco.pack(padx=20, pady=5, fill="x")

    campos = {}
    etiquetas = [
        ("nombre", "Nombre:"),
        ("ci", "Cédula (CI):"),
        ("nit", "NIT:"),
        ("monto_deuda", "Monto de la deuda:"),
        ("amortizacion", "Amortización:"),
    ]

    for i, (clave, texto) in enumerate(etiquetas):
        estilo_etiqueta(marco, texto, anchor="w").grid(
            row=i, column=0, sticky="w", pady=6
        )
        entrada = tk.Entry(
            marco,
            width=30,
            highlightthickness=1,
            highlightcolor=CELESTE,
            highlightbackground=CELESTE_CLARO,
            relief="solid",
            bd=1,
        )
        entrada.grid(row=i, column=1, pady=6, padx=8)
        campos[clave] = entrada

    def guardar_proveedor():
        nombre = campos["nombre"].get().strip()
        ci = campos["ci"].get().strip()
        nit = campos["nit"].get().strip()

        if not nombre or not ci:
            messagebox.showerror(
                "Datos incompletos",
                "Nombre y Cédula son obligatorios.",
                parent=formulario
            )
            return

        try:
            monto_deuda = float(campos["monto_deuda"].get().strip() or "0")
            amortizacion = float(campos["amortizacion"].get().strip() or "0")
        except ValueError:
            messagebox.showerror(
                "Dato inválido",
                "Monto de deuda y amortización deben ser números.",
                parent=formulario
            )
            return

        diferencia = monto_deuda - amortizacion
        if diferencia >= 0:
            saldo_deudor = diferencia
            saldo_acreedor = 0.0
        else:
            saldo_deudor = 0.0
            saldo_acreedor = abs(diferencia)

        try:
            cursor.execute(
                """
                INSERT INTO proveedores (
                    nombre, ci, nit, monto_deuda, amortizacion,
                    saldo_deudor, saldo_acreedor
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    nombre,
                    ci,
                    nit,
                    monto_deuda,
                    amortizacion,
                    saldo_deudor,
                    saldo_acreedor,
                ),
            )
            conexion.commit()
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "CI duplicada",
                "Ya existe un proveedor con esa cédula.",
                parent=formulario
            )
            return

        messagebox.showinfo(
            "Guardado",
            f"Proveedor {nombre} registrado.\n"
            f"Saldo deudor: Bs {formato_monto(saldo_deudor)}\n"
            f"Saldo acreedor: Bs {formato_monto(saldo_acreedor)}",
            parent=formulario
        )
        formulario.destroy()
        actualizar_lista_proveedores()

    estilo_boton(
        formulario,
        "Guardar",
        guardar_proveedor,
        AZUL,
        ancho=14,
    ).pack(pady=12)

    estilo_boton(
        formulario,
        "Cancelar",
        formulario.destroy,
        TEXTO_SUAVE,
        ancho=14,
    ).pack()


ventana_lista_clientes = None
tabla_lista_clientes = None
ventana_lista_proveedores = None
tabla_lista_proveedores = None


def _vaciar_tabla(tabla):
    for item in tabla.get_children():
        tabla.delete(item)


def actualizar_lista_clientes():
    global tabla_lista_clientes, ventana_lista_clientes
    if (
        tabla_lista_clientes is None
        or ventana_lista_clientes is None
        or not ventana_lista_clientes.winfo_exists()
    ):
        return
    _vaciar_tabla(tabla_lista_clientes)
    cursor.execute(
        """
        SELECT id, nombre, ci, nit, monto_deuda, amortizacion,
               saldo_deudor, saldo_acreedor
        FROM clientes
        ORDER BY id
        """
    )
    for fila in cursor.fetchall():
        tabla_lista_clientes.insert(
            "",
            "end",
            values=(
                fila[0],
                fila[1] or "",
                fila[2] or "",
                fila[3] or "",
                formato_monto(fila[4] or 0),
                formato_monto(fila[5] or 0),
                formato_monto(fila[6] or 0),
                formato_monto(fila[7] or 0),
            ),
        )


def actualizar_lista_proveedores():
    global tabla_lista_proveedores, ventana_lista_proveedores
    if (
        tabla_lista_proveedores is None
        or ventana_lista_proveedores is None
        or not ventana_lista_proveedores.winfo_exists()
    ):
        return
    _vaciar_tabla(tabla_lista_proveedores)
    cursor.execute(
        """
        SELECT id, nombre, ci, nit, monto_deuda, amortizacion,
               saldo_deudor, saldo_acreedor
        FROM proveedores
        ORDER BY id
        """
    )
    for fila in cursor.fetchall():
        tabla_lista_proveedores.insert(
            "",
            "end",
            values=(
                fila[0],
                fila[1] or "",
                fila[2] or "",
                fila[3] or "",
                formato_monto(fila[4] or 0),
                formato_monto(fila[5] or 0),
                formato_monto(fila[6] or 0),
                formato_monto(fila[7] or 0),
            ),
        )


def _crear_tabla_personas(marco):
    columnas = (
        "id",
        "nombre",
        "ci",
        "nit",
        "deuda",
        "amort",
        "s_deudor",
        "s_acred",
    )
    tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=14)
    encabezados = {
        "id": "Nº",
        "nombre": "Nombre",
        "ci": "CI",
        "nit": "NIT",
        "deuda": "Deuda",
        "amort": "Amortización",
        "s_deudor": "S. Deudor",
        "s_acred": "S. Acreedor",
    }
    anchos = {
        "id": 45,
        "nombre": 140,
        "ci": 90,
        "nit": 90,
        "deuda": 90,
        "amort": 100,
        "s_deudor": 90,
        "s_acred": 90,
    }
    alineaciones = {
        "id": "center",
        "nombre": "w",
        "ci": "center",
        "nit": "center",
        "deuda": "e",
        "amort": "e",
        "s_deudor": "e",
        "s_acred": "e",
    }
    for col in columnas:
        tabla.heading(col, text=encabezados[col])
        tabla.column(col, width=anchos[col], anchor=alineaciones[col])

    barra_y = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    barra_x = ttk.Scrollbar(marco, orient="horizontal", command=tabla.xview)
    tabla.configure(yscrollcommand=barra_y.set, xscrollcommand=barra_x.set)
    tabla.grid(row=0, column=0, sticky="nsew")
    barra_y.grid(row=0, column=1, sticky="ns")
    barra_x.grid(row=1, column=0, sticky="ew")
    marco.grid_rowconfigure(0, weight=1)
    marco.grid_columnconfigure(0, weight=1)
    return tabla


def mostrar_ventana_clientes():
    global ventana_lista_clientes, tabla_lista_clientes

    if ventana_lista_clientes is not None and ventana_lista_clientes.winfo_exists():
        ventana_lista_clientes.lift()
        actualizar_lista_clientes()
        return

    ventana_lista_clientes = tk.Toplevel(ventana)
    ventana_lista_clientes.title("Clientes")
    ventana_lista_clientes.geometry("900x480")
    ventana_lista_clientes.configure(bg=FONDO)

    estilo_etiqueta(
        ventana_lista_clientes,
        "LISTA DE CLIENTES",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco = tk.Frame(ventana_lista_clientes, bg=FONDO)
    marco.pack(fill="both", expand=True, padx=15, pady=5)
    tabla_lista_clientes = _crear_tabla_personas(marco)
    actualizar_lista_clientes()

    marco_botones_cli = tk.Frame(ventana_lista_clientes, bg=FONDO)
    marco_botones_cli.pack(pady=10)

    estilo_boton(
        marco_botones_cli,
        "NUEVA PERSONA",
        mostrar_formulario_cliente,
        CELESTE,
        ancho=16,
    ).pack(side="left", padx=8)

    estilo_boton(
        marco_botones_cli,
        "Actualizar",
        actualizar_lista_clientes,
        AZUL_MEDIO,
        ancho=12,
    ).pack(side="left", padx=8)

    estilo_boton(
        marco_botones_cli,
        "Cerrar",
        ventana_lista_clientes.destroy,
        TEXTO_SUAVE,
        ancho=12,
    ).pack(side="left", padx=8)


def mostrar_ventana_proveedores():
    global ventana_lista_proveedores, tabla_lista_proveedores

    if (
        ventana_lista_proveedores is not None
        and ventana_lista_proveedores.winfo_exists()
    ):
        ventana_lista_proveedores.lift()
        actualizar_lista_proveedores()
        return

    ventana_lista_proveedores = tk.Toplevel(ventana)
    ventana_lista_proveedores.title("Proveedores")
    ventana_lista_proveedores.geometry("900x480")
    ventana_lista_proveedores.configure(bg=FONDO)

    estilo_etiqueta(
        ventana_lista_proveedores,
        "LISTA DE PROVEEDORES",
        font=("Segoe UI", 14, "bold"),
        fg=AZUL_OSCURO,
    ).pack(pady=10)

    marco = tk.Frame(ventana_lista_proveedores, bg=FONDO)
    marco.pack(fill="both", expand=True, padx=15, pady=5)
    tabla_lista_proveedores = _crear_tabla_personas(marco)
    actualizar_lista_proveedores()

    marco_botones_prov = tk.Frame(ventana_lista_proveedores, bg=FONDO)
    marco_botones_prov.pack(pady=10)

    estilo_boton(
        marco_botones_prov,
        "NUEVO PROVEEDOR",
        mostrar_formulario_proveedor,
        AZUL_OSCURO,
        ancho=16,
    ).pack(side="left", padx=8)

    estilo_boton(
        marco_botones_prov,
        "Actualizar",
        actualizar_lista_proveedores,
        AZUL_MEDIO,
        ancho=12,
    ).pack(side="left", padx=8)

    estilo_boton(
        marco_botones_prov,
        "Cerrar",
        ventana_lista_proveedores.destroy,
        TEXTO_SUAVE,
        ancho=12,
    ).pack(side="left", padx=8)


# --- Interfaz principal ---
HERO_ANCHO, HERO_ALTO = 480, 170
ventana._img_hero = crear_imagen_degradado(
    HERO_ANCHO, HERO_ALTO, AZUL_OSCURO, CELESTE
)

hero = tk.Canvas(
    ventana,
    width=HERO_ANCHO,
    height=HERO_ALTO,
    highlightthickness=0,
    bd=0,
)
hero.pack(fill="x")
hero.create_image(0, 0, anchor="nw", image=ventana._img_hero)
hero.create_text(
    HERO_ANCHO // 2,
    42,
    text="CAJA DANTE",
    fill="white",
    font=("Segoe UI", 22, "bold"),
)
hero.create_text(
    HERO_ANCHO // 2,
    82,
    text="Saldo Actual",
    fill=CELESTE_CLARO,
    font=("Segoe UI", 11),
)

_id_saldo = hero.create_text(
    HERO_ANCHO // 2,
    130,
    text="Bs 0,00",
    fill="white",
    font=("Segoe UI", 26, "bold"),
)


class _ProxySaldo:
    def config(self, **kwargs):
        if "text" in kwargs:
            hero.itemconfig(_id_saldo, text=kwargs["text"])


etiqueta_saldo = _ProxySaldo()

tarjeta = tk.Frame(ventana, bg=TARJETA, padx=24, pady=24)
tarjeta.pack(fill="both", expand=True, padx=24, pady=20)

marco_botones = tk.Frame(tarjeta, bg=TARJETA)
marco_botones.pack(expand=True)

boton_ingreso = estilo_boton(
    marco_botones, "INGRESO", pedir_ingreso, CELESTE, ancho=15
)
boton_ingreso.grid(row=0, column=0, padx=10, pady=8)

boton_egreso = estilo_boton(
    marco_botones, "EGRESO", pedir_egreso, AZUL_OSCURO, ancho=15
)
boton_egreso.grid(row=0, column=1, padx=10, pady=8)

boton_extracto = estilo_boton(
    marco_botones, "EXTRACTO", mostrar_extracto, AZUL, ancho=20
)
boton_extracto.grid(row=1, column=0, columnspan=2, pady=10)

boton_clientes = estilo_boton(
    marco_botones, "CLIENTES", mostrar_ventana_clientes, CELESTE_FUERTE, ancho=15
)
boton_clientes.grid(row=2, column=0, padx=10, pady=8)

boton_proveedores = estilo_boton(
    marco_botones, "PROVEEDORES", mostrar_ventana_proveedores, AZUL_OSCURO, ancho=15
)
boton_proveedores.grid(row=2, column=1, padx=10, pady=8)

cargar_saldo_inicial()
actualizar_saldo()

ventana.mainloop()
