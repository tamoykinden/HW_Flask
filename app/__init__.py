from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

def create_app(config_class = Config):
    """Функция для создания приложения Flask"""
    # Инициализация приложения
    app = Flask(__name__)

    #Конфигурация из класса Config
    app.config.from_object(config_class)

    # Импортируем и создаем таблицы при запуске
    from app.database import create_tables
    create_tables()

    return app
