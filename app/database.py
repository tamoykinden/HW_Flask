from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session
from config import Config

Base = declarative_base()
engine = None
Session = None

def get_engine():
    global engine
    if engine is None:
        engine = create_engine(
            Config.DSN,
            echo=True,
            pool_size=5,
            max_overflow=10
        )
    return engine

def get_session():
    global Session
    if Session is None:
        Session = scoped_session(sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=get_engine()
        ))
    return Session

def get_db():
    """Функция для получения сессии базы данных"""
    session = get_session()
    try:
        yield session
    finally:
        session.remove()

def init_db(app):
    """Инициализация базы данных"""
    with app.app_context():
        Base.metadata.create_all(bind=get_engine())
        print("Таблицы успешно созданы!")
