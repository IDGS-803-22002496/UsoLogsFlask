import os
import logging
from logging.handlers import RotatingFileHandler
import uuid
from flask import Flask
from flask_security import Security, SQLAlchemyUserDatastore
from werkzeug.security import generate_password_hash
from flask_sqlalchemy import SQLAlchemy

# Creamos una instancia de SQLAlchemy
db = SQLAlchemy()

from .models import User, Role
user_datastore = SQLAlchemyUserDatastore(db, User, Role)

def create_app():
    app = Flask(__name__)
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.urandom(24)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@127.0.0.1/flasksecurity'
    
    # Configuración de Flask-Security para v4+
    app.config['SECURITY_PASSWORD_HASH'] = 'pbkdf2_sha256'
    app.config['SECURITY_PASSWORD_SALT'] = 'thisissecretsalt'
    
    # Configuración para Flask-Security 4.0+
    app.config['SECURITY_REGISTERABLE'] = True
    app.config['SECURITY_SEND_REGISTER_EMAIL'] = False
    
    # CORREGIDO: Nueva sintaxis para v4+
    app.config['SECURITY_USER_IDENTITY_ATTRIBUTES'] = [{'email': {'field': 'email'}}]
    
    # Configuración adicional
    app.config['SECURITY_LOGIN_USER_TEMPLATE'] = 'security/login.html'
    app.config['SECURITY_REGISTER_USER_TEMPLATE'] = 'security/register.html'
    
    # Configuración de logs
    logs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs')
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
    
    # Configurar logging a archivo con RotatingFileHandler
    file_handler = RotatingFileHandler(
        os.path.join(logs_dir, 'app.log'),
        maxBytes=102400,
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    
    # Conectando los modelos a flask-security
    security = Security(app, user_datastore)
    
    db.init_app(app)
    
    with app.app_context():
        # Crear tablas si no existen
        db.create_all()
        
        # Log: Inicio de la aplicación
        app.logger.info('=== APLICACIÓN INICIADA ===')
        
        # Creando los roles
        user_datastore.find_or_create_role(name='admin', description='Administrator')
        user_datastore.find_or_create_role(name='end-user', description='End User')
        
        # Generar contraseña encriptada
        encrypted_password = generate_password_hash('password', method='pbkdf2:sha256')
        
        # Crear usuario con nombre completo
        if not user_datastore.find_user(email='jose@example.com'):
            user_datastore.create_user(
                name='José Osvaldo Muñoz Olivares', 
                email='jose@example.com', 
                password=encrypted_password,
                active=True
            )
            app.logger.info('Usuario creado: José Osvaldo Muñoz Olivares (jose@example.com)')
        
        # Usuario administrador
        if not user_datastore.find_user(email='admin@example.com'):
            user_datastore.create_user(
                name='Administrador Sistema', 
                email='admin@example.com', 
                password=encrypted_password,
                active=True
            )
            app.logger.info('Usuario creado: Administrador Sistema (admin@example.com)')
        
        db.session.commit()
        
        # Asignar roles
        user_datastore.add_role_to_user(user_datastore.find_user(email='jose@example.com'), 'end-user')
        user_datastore.add_role_to_user(user_datastore.find_user(email='admin@example.com'), 'admin')
        
        db.session.commit()
        app.logger.info('Roles asignados correctamente')
    
    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)
    
    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    return app