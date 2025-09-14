from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import Config

Base = declarative_base()

engine = create_engine(Config.DSN, echo=True, pool_size=5,max_overflow=20)

Session = sessionmaker(bind=engine,autocommit=False,autoflush=False)

def get_db():
    """Функция для получения сессии базы данных"""
    db = Session()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Создает все таблицы в базе данных"""
    Base.metadata.create_all(bind=engine)
    print("Таблицы успешно созданы!")
