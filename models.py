# ============================================================
# models.py — Creación de tablas e inserción de datos iniciales
# ============================================================
import sqlite3
from database import get_connection

def crear_tablas():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS productos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT    NOT NULL,
            precio      REAL    NOT NULL,
            descripcion TEXT
        );

        CREATE TABLE IF NOT EXISTS clientes (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            telefono        TEXT    UNIQUE NOT NULL,
            fecha_registro  DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS interes_compra (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id  INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            fecha_hora  DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id)  REFERENCES clientes(id),
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        );
    """)

    # Insertar productos de ejemplo solo si la tabla está vacía
    cur.execute("SELECT COUNT(*) FROM productos")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO productos (nombre, precio, descripcion) VALUES (?, ?, ?)",
            [
                ("Producto A", 9990,  "Descripción del Producto A"),
                ("Producto B", 19990, "Descripción del Producto B"),
                ("Producto C", 29990, "Descripción del Producto C"),
            ]
        )

    conn.commit()
    conn.close()
    print("✅ Base de datos lista.")
