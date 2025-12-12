import os
import sys
from flask import Flask, session
from flask_login import LoginManager
from flask_session import Session

# Importar desde db_models.py (resuelve conflicto entre models.py y models/)
from db_models import db, Usuario

from config import Config

# Importar blueprints
from controller.account_controller import account_bp
from controller.amigos_controller import amigos_bp
from controller.biblioteca_controller import biblioteca_bp
from controller.carrito_controller import carrito_bp
from controller.home_controller import home_bp
from controller.inventario_controller import inventario_bp
from controller.tienda_controller import tienda_bp
from controller.tienda_items_controller import tienda_items_bp
from controller.usuarios_controller import usuarios_bp


class CurrentUser:
    """Objeto para representar el usuario actual en templates"""
    def __init__(self, user_id=None, user_name=None, user_role=None):
        self.user_id = user_id
        self.user_name = user_name
        self.user_role = user_role
        self.nombre_usuario = user_name  # Compatibilidad con template
    
    @property
    def is_authenticated(self):
        return self.user_id is not None


def create_app():
    """Factory function para crear la aplicación Flask"""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializar extensiones
    db.init_app(app)
    Session(app)
    
    # Context processor para proporcionar current_user en templates
    @app.context_processor
    def inject_current_user():
        """Inyecta current_user en los templates basado en la sesión"""
        user_id = session.get('user_id')
        user_name = session.get('user_name')
        user_role = session.get('user_role')
        
        current_user = CurrentUser(
            user_id=user_id,
            user_name=user_name,
            user_role=user_role
        )
        return {'current_user': current_user}
    
    # Configurar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "account.login"
    login_manager.login_message = "Por favor inicia sesión para acceder."

    @login_manager.user_loader
    def load_user(user_id):
        """Cargar usuario desde BD"""
        with app.app_context():
            return Usuario.query.get(int(user_id))

    # Registrar blueprints (no crear tablas aquí para evitar bloqueo)
    blueprints = [
        (account_bp, "Account"),
        (amigos_bp, "Amigos"),
        (biblioteca_bp, "Biblioteca"),
        (carrito_bp, "Carrito"),
        (home_bp, "Home"),
        (inventario_bp, "Inventario"),
        (tienda_bp, "Tienda"),
        (tienda_items_bp, "Tienda Items"),
        (usuarios_bp, "Usuarios"),
    ]
    
    for blueprint, name in blueprints:
        try:
            app.register_blueprint(blueprint)
            print(f"[OK] Blueprint '{name}' registrado")
        except Exception as e:
            print(f"[ERROR] Error registrando blueprint '{name}': {e}")

    # Manejo de errores
    @app.errorhandler(404)
    def not_found(error):
        return {"error": "Página no encontrada"}, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "Error interno del servidor"}, 500

    return app


# Crear instancia de la aplicación
app = create_app()

if __name__ == "__main__":
    # Crear tablas de BD al iniciar
    with app.app_context():
        try:
            db.create_all()
            print("[OK] Tablas de BD creadas/verificadas")
        except Exception as e:
            print(f"[ERROR] Error al crear tablas: {e}")
    
    print("\n" + "="*50)
    print("  [*] Steam OG - Iniciando...")
    print("="*50 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
