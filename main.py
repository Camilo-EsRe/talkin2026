import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from core.auth_service import AuthService
from data.user_repository import UserRepository

# Configuración de rutas
base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, 'ui', 'templates')

app = Flask(__name__, template_folder=template_dir)
app.secret_key = 'talkin2026_pro_key'

# --- RUTA: LOGIN (INICIO) ---
@app.route('/')
def index():
    return render_template('login.html')

# --- RUTA: PROCESAR LOGIN ---
@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('correo')
    password = request.form.get('password')
    result = AuthService.login(email, password)
    
    if result["success"]:
        session['user_email'] = email 
        
        # Consultamos si el usuario es administrador
        user_data = UserRepository.get_user_by_email(email)
        
        if user_data and user_data.get('es_admin') == 1:
            return redirect(url_for('admin_panel'))
        else:
            return redirect(url_for('dashboard'))
    else:
        flash(result["message"])
        return redirect(url_for('index'))

# --- RUTA: REGISTRO ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombres = request.form.get('nombres')
        apellidos = request.form.get('apellidos')
        telefono = request.form.get('telefono')
        correo = request.form.get('correo')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            flash("Las contraseñas no coinciden")
            return redirect(url_for('register'))

        result = AuthService.register_user(nombres, apellidos, telefono, correo, password)
        
        if result["success"]:
            flash(result["message"])
            return redirect(url_for('index'))
        else:
            flash(result["message"])
            return redirect(url_for('register'))

    return render_template('register.html')

# --- RUTA: DASHBOARD (USUARIO) ---
@app.route('/dashboard')
def dashboard():
    if 'user_email' not in session:
        return redirect(url_for('index'))
    
    # Obtenemos los datos del usuario logueado
    user_data = UserRepository.get_user_by_email(session['user_email'])
    
    # LLAMAMOS A TU MÉTODO para traer los productos reales
    productos_db = UserRepository.get_all_products()
    
    # Pasamos 'productos=productos_db' al HTML
    return render_template('dashboard.html', user=user_data, productos=productos_db)

# --- RUTA: RECLAMAR BONO (AJAX) ---
@app.route('/reclamar_bono', methods=['POST'])
def reclamar_bono():
    if 'user_email' not in session:
        return jsonify({"success": False, "message": "Sesión no iniciada"}), 401
        
    email = session.get('user_email')
    user = UserRepository.get_user_by_email(email)
    
    if user['bono_reclamado'] == 0:
        nuevos_puntos = user['puntos'] + 100
        UserRepository.actualizar_puntos_db(user['id_usuario'], nuevos_puntos, bono_estado=1)
        return jsonify({"success": True, "puntos": nuevos_puntos})
    
    return jsonify({"success": False, "message": "Bono ya reclamado"})

# --- PANEL ADMINISTRADOR ---
@app.route('/admin')
def admin_panel():
    if 'user_email' not in session:
        return redirect(url_for('index'))
    
    user = UserRepository.get_user_by_email(session['user_email'])
    if not user or user.get('es_admin') != 1:
        return redirect(url_for('dashboard'))

    # Traemos todos los usuarios para mostrarlos en la tabla
    usuarios = UserRepository.get_all_users()
    productos = UserRepository.get_all_products() # Debes crear este método en tu repo
    
    return render_template('admin.html', usuarios=usuarios, productos=productos)

# --- RUTA: ACTUALIZAR PUNTOS (ADMIN) ---
@app.route('/admin/update', methods=['POST'])
def update_points():
    if 'user_email' not in session:
        return redirect(url_for('index'))

    # Validar que quien opera sea admin
    admin = UserRepository.get_user_by_email(session['user_email'])
    if not admin or admin.get('es_admin') != 1:
        return "No autorizado", 403

    correo_objetivo = request.form.get('correo_usuario')
    cantidad = int(request.form.get('cantidad'))
    accion = request.form.get('accion') # 'sumar' o 'restar'
    
    # Buscar al usuario por el correo ingresado en el panel
    user_target = UserRepository.get_user_by_email(correo_objetivo)
    
    if user_target:
        puntos_actuales = user_target['puntos']
        
        if accion == 'sumar':
            nuevos_puntos = puntos_actuales + cantidad
        else:
            nuevos_puntos = puntos_actuales - cantidad
            if nuevos_puntos < 0: nuevos_puntos = 0 # Evitar puntos negativos

        UserRepository.actualizar_puntos_db(user_target['id_usuario'], nuevos_puntos)
        flash(f"Se han actualizado los puntos de {correo_objetivo}")
    else:
        flash("El correo ingresado no pertenece a ningún usuario registrado.")
        
    return redirect(url_for('admin_panel'))

# --- RUTA: LOGOUT ---
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/admin/usuarios')
def admin_usuarios():
    # Nota: Aquí deberías validar si el usuario en sesión realmente es admin
    if 'user_email' not in session:
        return redirect(url_for('login'))
        
    usuarios = UserRepository.get_all_users()
    return render_template('admin_panel.html', usuarios=usuarios)

@app.route('/admin/redimir', methods=['POST'])
def admin_redimir():

    email = request.form.get('correo_usuario')
    producto_id = request.form.get('producto_id')

    # 🔴 DEBUG (puedes borrarlo luego)
    print("EMAIL:", email)
    print("PRODUCTO_ID:", producto_id)

    # ⚠️ convertir a entero (MUY IMPORTANTE)
    try:
        producto_id = int(producto_id)
    except:
        flash("❌ ID de producto inválido", "error")
        return redirect(url_for('admin_panel'))

    success, message = UserRepository.redimir_premio_admin(email, producto_id)

    # 🔥 AQUÍ ESTÁ LO QUE TE FALTABA
    if success:
        flash(f"🎁 {message}", "success")
    else:
        flash(f"❌ {message}", "error")

    return redirect(url_for('admin_panel'))

if __name__ == "__main__":
    app.run(debug=True)