import sqlite3
import os
from werkzeug.security import generate_password_hash

def init_db():
    # Si existe la base de datos previa, la elimina para aplicar el nuevo esquema limpio
    if os.path.exists('trakashats.db'):
        os.remove('trakashats.db')

    conn = sqlite3.connect('trakashats.db')
    cursor = conn.cursor()

    # 1. Tabla de Productos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            precio_original REAL,
            descuento INTEGER DEFAULT 0,
            visera TEXT NOT NULL,
            tallas TEXT NOT NULL,
            colores TEXT NOT NULL,
            imagen TEXT NOT NULL
        )
    ''')

    # 2. Tabla de Usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # 3. Tabla Encabezado de Pedidos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            total REAL NOT NULL,
            tarjeta_ultimos4 TEXT NOT NULL,
            estado TEXT DEFAULT 'En preparación',
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    ''')

    # 4. Tabla Detalle de Artículos Comprados en cada Pedido
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pedido_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            nombre_producto TEXT NOT NULL,
            talla TEXT NOT NULL,
            color TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            imagen TEXT NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos (id)
        )
    ''')

    # CATÁLOGO AMPLIADO DE GORRAS (14 Productos)
    productos_iniciales = [
        (
            "Gorra Snapback Trakas Classic Black",
            "Snapback",
            799.00,
            999.00,
            20,
            "Plana",
            "Ajustable",
            "Negro, Blanco, Rojo",
            "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Fitted 59FIFTY Street Edition",
            "Fitted",
            899.00,
            None,
            0,
            "Plana",
            "7 1/4, 7 3/8, 7 1/2, 7 5/8",
            "Azul Marino, Negro",
            "https://images.unsplash.com/photo-1521369984125-6509f51258a2?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Trucker Mesh Cyber Grey",
            "Trucker",
            649.00,
            799.00,
            18,
            "Curva",
            "Ajustable",
            "Gris, Negro, Verde Oliva",
            "https://images.unsplash.com/photo-1575428652377-a2d80e2277fc?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Dad Hat Vintage Washed",
            "Dad Hat",
            549.00,
            None,
            0,
            "Curva",
            "Ajustable",
            "Beige, Café, Negro",
            "https://images.unsplash.com/photo-1534215754734-18e55d13e346?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Edición Especial Gold Logo",
            "Edición Especial",
            1099.00,
            1299.00,
            15,
            "Plana",
            "Ajustable",
            "Negro/Dorado",
            "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Minimalist Embroidery Black",
            "Novedades",
            699.00,
            None,
            0,
            "Curva",
            "Ajustable",
            "Negro Total",
            "https://images.unsplash.com/photo-1576871337622-98d48d1cf531?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Snapback Flame Edition Red",
            "Snapback",
            849.00,
            999.00,
            15,
            "Plana",
            "Ajustable",
            "Rojo Fuego, Negro",
            "https://images.unsplash.com/photo-1576871337632-b9aef4c17ab9?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Fitted NY Style Navy Blue",
            "Fitted",
            929.00,
            None,
            0,
            "Plana",
            "7 1/8, 7 1/4, 7 3/8, 7 1/2",
            "Azul Marino",
            "https://images.unsplash.com/photo-1517423568366-8b83523034fd?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Trucker Camo Outdoor Ops",
            "Trucker",
            679.00,
            799.00,
            15,
            "Curva",
            "Ajustable",
            "Camuflaje Militar, Negro",
            "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Dad Hat Pastel Soft Pink",
            "Dad Hat",
            529.00,
            None,
            0,
            "Curva",
            "Ajustable",
            "Rosa Pastel, Lavanda, Menta",
            "https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Beanie Ribbed Winter Heavy",
            "Novedades",
            499.00,
            599.00,
            16,
            "Sin Visera",
            "Unitalla",
            "Negro, Gris Marengo, Mostaza",
            "https://images.unsplash.com/photo-1576871337622-98d48d1cf531?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Snapback Retro Neon 90s",
            "Snapback",
            789.00,
            None,
            0,
            "Plana",
            "Ajustable",
            "Multicolor Neón",
            "https://images.unsplash.com/photo-1556306535-0f09a537f0a3?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Fitted Metallic Chrome Emblem",
            "Edición Especial",
            1149.00,
            1399.00,
            18,
            "Plana",
            "7 1/4, 7 3/8, 7 1/2",
            "Negro/Plata Cromado",
            "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=800&auto=format&fit=crop"
        ),
        (
            "Gorra Trucker All White Pure Mesh",
            "Trucker",
            629.00,
            None,
            0,
            "Curva",
            "Ajustable",
            "Blanco Puro",
            "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=800&auto=format&fit=crop"
        )
    ]
    
    cursor.executemany('''
        INSERT INTO productos (nombre, categoria, precio, precio_original, descuento, visera, tallas, colores, imagen)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', productos_iniciales)

    # Usuario cliente de prueba
    admin_pw = generate_password_hash("trakas123")
    cursor.execute('''
        INSERT INTO usuarios (nombre, email, password)
        VALUES (?, ?, ?)
    ''', ("Cliente Trakas", "cliente@trakas.com", admin_pw))

    conn.commit()
    conn.close()
    print("✅ Base de datos recreada con catálogo extendido y tabla de detalles de pedido.")

if __name__ == '__main__':
    init_db()