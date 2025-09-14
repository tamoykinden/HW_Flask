from flask import Flask
from config import Config

def create_app(config_class=Config):
    """Функция для создания приложения Flask"""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Регистрируем Blueprint
    from app.routes import bp as ads_bp
    app.register_blueprint(ads_bp)
    
    # Инициализация базы данных
    from app.database import init_db
    init_db(app)

    @app.route('/')
    def hello():
        return {'message': 'Advertisement API is working!', 'endpoints': {
            'GET /ads': 'Get all advertisements',
            'POST /ads': 'Create new advertisement',
            'GET /ads/<id>': 'Get specific advertisement',
            'PUT /ads/<id>': 'Update advertisement',
            'DELETE /ads/<id>': 'Delete advertisement',
            'POST /register': 'Register new user',
            'POST /login': 'Login user'
        }}

    return app