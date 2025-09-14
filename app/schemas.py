from pydantic import BaseModel, Field, ConfigDict, validator
from typing import Optional
from datetime import datetime
import re

class UserCreate(BaseModel):
    """Схема для создания пользователя"""
    email: str = Field(..., description="Email пользователя")
    password: str = Field(..., min_length=6, description="Пароль")

    @validator('email')
    def validate_email(cls, v):
        """Простая валидация email"""
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError('Invalid email format')
        return v

class UserLogin(BaseModel):
    """Схема для входа пользователя"""
    email: str
    password: str

    @validator('email')
    def validate_email(cls, v):
        """Простая валидация email"""
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError('Invalid email format')
        return v

class UserResponse(BaseModel):
    """Схема для ответа с пользователем"""
    id: int
    email: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class AdvertisementCreate(BaseModel):
    """Схема для создания объявления"""
    title: str = Field(..., min_length=1, max_length=100, description="Заголовок объявления")
    description: str = Field(..., min_length=1, max_length=2000, description="Описание объявления")

class AdvertisementResponse(BaseModel):
    """Схема для ответа с объявлением"""
    id: int
    title: str
    description: str
    created_at: datetime
    owner_id: int
    owner_email: str
    
    model_config = ConfigDict(from_attributes=True)

class AdvertisementUpdate(BaseModel):
    """Схема для обновления объявления"""
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, min_length=1, max_length=2000)

class Token(BaseModel):
    """Схема для JWT токена"""
    access_token: str
    token_type: str = "bearer"

class ErrorResponse(BaseModel):
    """Схема для ошибок"""
    error: str
    details: Optional[str] = None