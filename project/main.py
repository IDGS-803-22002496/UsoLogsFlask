from flask import Blueprint, render_template, current_app
from flask_security import login_required, current_user

main = Blueprint('main', __name__)

@main.route('/')
def index():
    current_app.logger.info('Página de inicio cargada')
    return render_template('index.html')

@main.route('/profile')
@login_required
def profile():
    # Log: Acceso al perfil
    current_app.logger.info(f'Acceso a perfil - Usuario ID: {current_user.id} - Email: {current_user.email} - Nombre: {current_user.name}')
    return render_template('profile.html', name=current_user.name)