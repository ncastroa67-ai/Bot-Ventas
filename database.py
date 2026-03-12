# ============================================================
# database.py — Funciones de acceso a la base de datos
# ============================================================
import sqlite3

DB_PATH = "ventas.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre
    return conn

# ── Productos ────────────────────────────────────────────────

def obtener_productos():
    """Retorna todos los productos disponibles"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, precio, descripcion FROM productos ORDER BY id")
    productos = [dict(r) for r in cur.fetchall()]
    conn.close()
    return productos

def obtener_producto_por_id(producto_id):
    """Retorna un producto específico por su ID"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, precio, descripcion FROM productos WHERE id = ?", (producto_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# ── Clientes ─────────────────────────────────────────────────

def obtener_o_crear_cliente(telefono):
    """Busca el cliente por teléfono; si no existe, lo registra"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM clientes WHERE telefono = ?", (telefono,))
    row = cur.fetchone()
    if row:
        cliente_id = row["id"]
    else:
        cur.execute("INSERT INTO clientes (telefono) VALUES (?)", (telefono,))
        conn.commit()
        cliente_id = cur.lastrowid
    conn.close()
    return cliente_id

# ── Interés de compra ─────────────────────────────────────────

def registrar_interes(cliente_id, producto_id):
    """Guarda que un cliente quiere comprar un producto"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO interes_compra (cliente_id, producto_id) VALUES (?, ?)",
        (cliente_id, producto_id)
    )
    conn.commit()
    conn.close()
