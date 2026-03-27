from flask import (Blueprint, flash, redirect, render_template, request,
                   url_for, current_app)
from flask_security import login_required, login_user, logout_user, current_user
from werkzeug.security import check_password_hash, generate_password_hash

from . import db, user_datastore
from .models import User

auth = Blueprint('auth', __name__, url_prefix='/security')

@auth.route('/login')
def login():
    return render_template('security/login.html')

@auth.route('/login', methods=['POST'])
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    remember = True if request.form.get('remember') else False
    
    # Log: Intento de login
    current_app.logger.info(f'Intento de login - Email: {email}')
    
    user = User.query.filter_by(email=email).first()
    
    if not user or not check_password_hash(user.password, password):
        # Log: Intento fallido
        current_app.logger.warning(f'Login fallido - Email: {email}')
        flash('El correo o la contraseña son incorrectos')
        return redirect(url_for('auth.login'))
    
    # Log: Login exitoso con nombre completo
    current_app.logger.info(f'✅ LOGIN EXITOSO - Usuario ID: {user.id} - Email: {email} - Nombre: {user.name}')
    
    login_user(user, remember=remember)
    return redirect(url_for('main.profile'))

@auth.route('/register')
def register():
    return render_template('security/register.html')

@auth.route('/register', methods=['POST'])
def register_post():
    email = request.form.get('email')
    name = request.form.get('name')
    password = request.form.get('password')
    
    # Log: Intento de registro
    current_app.logger.info(f'Intento de registro - Email: {email}, Nombre: {name}')
    
    user = User.query.filter_by(email=email).first()
    
    if user:
        current_app.logger.warning(f'Registro fallido - Email ya existe: {email}')
        flash('Ese correo electronico ya existe')
        return redirect(url_for('auth.register'))
    
    # Crear nuevo usuario
    user_datastore.create_user(
        name=name, 
        email=email,
        password=generate_password_hash(password, method='pbkdf2:sha256'),
        active=True
    )
    
    db.session.commit()
    
    # Log: Registro exitoso
    new_user = User.query.filter_by(email=email).first()
    current_app.logger.info(f'✅ REGISTRO EXITOSO - Usuario ID: {new_user.id} - Email: {email} - Nombre: {name}')
    
    flash('Registro exitoso. Ahora puedes iniciar sesión.')
    return redirect(url_for('auth.login'))

@auth.route('/logout')
@login_required
def logout():
    if current_user.is_authenticated:
        current_app.logger.info(f'🚪 LOGOUT - Usuario ID: {current_user.id} - Email: {current_user.email} - Nombre: {current_user.name}')
    logout_user()
    flash('Has cerrado sesión correctamente.')
    return redirect(url_for('main.index'))