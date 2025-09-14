from sqlalchemy import Column, Integer, String, Text, DateTime, func
from datetime import datetime, timezone
from app.database import Base

class Advertisement(Base):
    """Модель объявления - представляет таблицу в базе данных"""
    __tablename__ = 'advertisements'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(length=40), nullable=False)
    description = Column(Text(length=2000), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    owner = Column(String(100), nullable=False)

    def to_dict(self):
        """
        Преобразует объект объявления в словарь"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'owner': self.owner
        }
    
    def __repr__(self):
        """
        Строковое представление объекта"""
        return f'<Advertisement {self.title}>'
