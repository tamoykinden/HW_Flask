from flask import request, jsonify
from functools import wraps
import jwt
from datetime import datetime, timedelta
from config import Config
from app.database import get_db
from app.models import User
from app.schemas import ErrorResponse

def create_jwt_token(user_id):
    """Создание JWT токена"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')

def verify_jwt_token(token):
    """Проверка JWT токена"""
    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def login_required(f):
    """Декоратор для проверки авторизации"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify(ErrorResponse(error="Authorization required").model_dump()), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_jwt_token(token)
        
        if not payload:
            return jsonify(ErrorResponse(error="Invalid or expired token").model_dump()), 401
        
        request.user_id = payload['user_id']
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Получение текущего пользователя"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    payload = verify_jwt_token(token)
    
    if not payload:
        return None
    
    db = next(get_db())
    user = db.query(User).filter(User.id == payload['user_id']).first()
    return user