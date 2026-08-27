from flask import Flask, render_template, request, jsonify, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'trakashats_secret_key_ultra_segura'

def get_db_connection():
    conn = sqlite3.connect('trakashats.db')
    conn.row_factory = sqlite3.Row
    return conn

# -------------------------------------------------------------
# RUTAS DE PÁGINAS Y VISTAS
# -------------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')

# -------------------------------------------------------------
# API DE PRODUCTOS (CATÁLOGO AMPLIADO)
# -------------------------------------------------------------

@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    categoria = request.args.get('categoria', '')
    visera = request.args.get('visera', '')
    busqueda = request.args.get('q', '')

    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM productos WHERE 1=1"
    params = []

    if categoria and categoria != 'Todas':
        query += " AND categoria = ?"
        params.append(categoria)
    
    if visera and visera != 'Todas':
        query += " AND visera = ?"
        params.append(visera)

    if busqueda:
        query += " AND (nombre LIKE ? OR categoria LIKE ?)"
        params.append(f"%{busqueda}%")
        params.append(f"%{busqueda}%")

    productos = cursor.execute(query, params).fetchall()
    conn.close()

    return jsonify([dict(p) for p in productos])

# -------------------------------------------------------------
# API DE AUTENTICACIÓN
# -------------------------------------------------------------

@app.route('/api/registro', methods=['POST'])
def registro():
    data = request.get_json()
    nombre = data.get('nombre')
    email = data.get('email')
    password = data.get('password')

    if not nombre or not email or not password:
        return jsonify({'error': 'Todos los campos son obligatorios'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        pw_hash = generate_password_hash(password)
        cursor.execute(
            'INSERT INTO usuarios (nombre, email, password) VALUES (?, ?, ?)',
            (nombre, email, pw_hash)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()

        session['usuario_id'] = user_id
        session['usuario_nombre'] = nombre
        session['usuario_email'] = email

        return jsonify({
            'message': 'Usuario registrado con éxito',
            'usuario': {'id': user_id, 'nombre': nombre, 'email': email}
        })
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'El correo electrónico ya se encuentra registrado'}), 400

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Correo y contraseña son requeridos'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    usuario = cursor.execute('SELECT * FROM usuarios WHERE email = ?', (email,)).fetchone()
    conn.close()

    if usuario and check_password_hash(usuario['password'], password):
        session['usuario_id'] = usuario['id']
        session['usuario_nombre'] = usuario['nombre']
        session['usuario_email'] = usuario['email']

        return jsonify({
            'message': 'Inicio de sesión exitoso',
            'usuario': {
                'id': usuario['id'],
                'nombre': usuario['nombre'],
                'email': usuario['email']
            }
        })

    return jsonify({'error': 'Credenciales incorrectas'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Sesión cerrada exitosamente'})

@app.route('/api/session', methods=['GET'])
def obtener_sesion():
    if 'usuario_id' in session:
        return jsonify({
            'autenticado': True,
            'usuario': {
                'id': session['usuario_id'],
                'nombre': session['usuario_nombre'],
                'email': session['usuario_email']
            }
        })
    return jsonify({'autenticado': False})

# -------------------------------------------------------------
# API DE CHECKOUT Y DETALLE DE PEDIDOS INTERACTIVOS
# -------------------------------------------------------------

@app.route('/api/checkout', methods=['POST'])
def checkout():
    if 'usuario_id' not in session:
        return jsonify({'error': 'Debes iniciar sesión para completar la compra'}), 401

    data = request.get_json()
    total = data.get('total', 0)
    tarjeta = data.get('tarjeta', '0000')
    items = data.get('items', [])
    ultimos4 = tarjeta[-4:] if len(tarjeta) >= 4 else '4321'

    if not total or float(total) <= 0 or not items:
        return jsonify({'error': 'El carrito no contiene productos válidos'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Guardar encabezado del pedido
    cursor.execute('''
        INSERT INTO pedidos (usuario_id, total, tarjeta_ultimos4, estado)
        VALUES (?, ?, ?, ?)
    ''', (session['usuario_id'], float(total), ultimos4, 'En preparación'))
    
    pedido_id = cursor.lastrowid

    # Guardar detalle de cada artículo comprado
    for item in items:
        cursor.execute('''
            INSERT INTO pedido_items (pedido_id, nombre_producto, talla, color, cantidad, precio_unitario, imagen)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            pedido_id,
            item.get('nombre'),
            item.get('talla'),
            item.get('color'),
            item.get('cantidad'),
            float(item.get('precio')),
            item.get('imagen')
        ))

    conn.commit()
    conn.close()

    return jsonify({
        'message': '¡Compra realizada con éxito!',
        'pedido_id': pedido_id
    })

@app.route('/api/pedidos', methods=['GET'])
def mis_pedidos():
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autorizado'}), 401

    conn = get_db_connection()
    cursor = conn.cursor()
    
    pedidos = cursor.execute('''
        SELECT id, total, tarjeta_ultimos4, estado, fecha
        FROM pedidos
        WHERE usuario_id = ?
        ORDER BY fecha DESC
    ''', (session['usuario_id'],)).fetchall()

    resultado = []
    for p in pedidos:
        p_dict = dict(p)
        # Traer artículos de este pedido
        items = cursor.execute('''
            SELECT nombre_producto, talla, color, cantidad, precio_unitario, imagen
            FROM pedido_items
            WHERE pedido_id = ?
        ''', (p['id'],)).fetchall()
        
        p_dict['items'] = [dict(i) for i in items]
        resultado.append(p_dict)

    conn.close()
    return jsonify(resultado)

if __name__ == '__main__':
    app.run(debug=True, port=5000)