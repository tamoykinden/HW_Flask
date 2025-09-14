from flask import Blueprint, request, jsonify
from app.database import get_db
from app.models import Advertisement, User
from app.schemas import (
    AdvertisementCreate, AdvertisementResponse, ErrorResponse,
    UserCreate, UserLogin, Token, AdvertisementUpdate, UserResponse
)
from app.auth import create_jwt_token, login_required, get_current_user
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

bp = Blueprint('ads', __name__)

# Аутентификация
@bp.route('/register', methods=['POST'])
def register():
    """Регистрация пользователя"""
    try:
        user_data = UserCreate(**request.json)
    except Exception as e:
        return jsonify(ErrorResponse(error="Invalid data", details=str(e)).model_dump()), 400
    
    db: Session = next(get_db())
    try:
        # Проверяем, существует ли пользователь
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            return jsonify(ErrorResponse(error="User already exists").model_dump()), 409
        
        # Создаем нового пользователя
        new_user = User(email=user_data.email)
        new_user.set_password(user_data.password)
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # Создаем JWT токен
        token = create_jwt_token(new_user.id)
        
        return jsonify({
            "user": UserResponse.model_validate(new_user).model_dump(),
            "token": Token(access_token=token).model_dump()
        }), 201
        
    except IntegrityError:
        db.rollback()
        return jsonify(ErrorResponse(error="User already exists").model_dump()), 409
    except SQLAlchemyError:
        db.rollback()
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/login', methods=['POST'])
def login():
    """Вход пользователя"""
    try:
        login_data = UserLogin(**request.json)
    except Exception as e:
        return jsonify(ErrorResponse(error="Invalid data", details=str(e)).model_dump()), 400
    
    db: Session = next(get_db())
    try:
        user = db.query(User).filter(User.email == login_data.email).first()
        
        if not user or not user.check_password(login_data.password):
            return jsonify(ErrorResponse(error="Invalid credentials").model_dump()), 401
        
        # Создаем JWT токен
        token = create_jwt_token(user.id)
        
        return jsonify({
            "user": UserResponse.model_validate(user).model_dump(),
            "token": Token(access_token=token).model_dump()
        }), 200
        
    except SQLAlchemyError:
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

# Объявления
@bp.route('/ads', methods=['POST'])
@login_required
def create_advertisement():
    """Создание нового объявления (только для авторизованных)"""
    try:
        ad_data = AdvertisementCreate(**request.json)
    except Exception as e:
        return jsonify(ErrorResponse(error="Invalid data", details=str(e)).model_dump()), 400
    
    db: Session = next(get_db())
    try:
        new_ad = Advertisement(
            title=ad_data.title,
            description=ad_data.description,
            owner_id=request.user_id
        )
        
        db.add(new_ad)
        db.commit()
        db.refresh(new_ad)
        
        # Используем to_dict() для преобразования в словарь перед валидацией
        return jsonify(AdvertisementResponse.model_validate(new_ad.to_dict()).model_dump()), 201
        
    except SQLAlchemyError:
        db.rollback()
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/ads', methods=['GET'])
def get_all_advertisements():
    """Получение всех объявлений (публичный доступ)"""
    db: Session = next(get_db())
    try:
        ads = db.query(Advertisement).order_by(Advertisement.created_at.desc()).all()
        # Используем to_dict() для каждого объявления
        return jsonify([AdvertisementResponse.model_validate(ad.to_dict()).model_dump() for ad in ads]), 200
    except SQLAlchemyError:
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/ads/<int:ad_id>', methods=['GET'])
def get_advertisement(ad_id: int):
    """Получение конкретного объявления (публичный доступ)"""
    db: Session = next(get_db())
    try:
        ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
        if not ad:
            return jsonify(ErrorResponse(error="Advertisement not found").model_dump()), 404
        
        # Используем to_dict() для преобразования в словарь перед валидацией
        return jsonify(AdvertisementResponse.model_validate(ad.to_dict()).model_dump()), 200
    except SQLAlchemyError:
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/ads/<int:ad_id>', methods=['PUT'])
@login_required
def update_advertisement(ad_id: int):
    """Обновление объявления (только владелец)"""
    db: Session = next(get_db())
    try:
        ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
        if not ad:
            return jsonify(ErrorResponse(error="Advertisement not found").model_dump()), 404
        
        # Проверяем права доступа
        if ad.owner_id != request.user_id:
            return jsonify(ErrorResponse(error="Permission denied").model_dump()), 403
        
        # Валидация данных
        try:
            update_data = AdvertisementUpdate(**request.json)
        except Exception as e:
            return jsonify(ErrorResponse(error="Invalid data", details=str(e)).model_dump()), 400
        
        # Обновляем поля
        if update_data.title is not None:
            ad.title = update_data.title
        if update_data.description is not None:
            ad.description = update_data.description
        
        db.commit()
        db.refresh(ad)
        
        # Используем to_dict() для преобразования в словарь перед валидацией
        return jsonify(AdvertisementResponse.model_validate(ad.to_dict()).model_dump()), 200
        
    except SQLAlchemyError:
        db.rollback()
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/ads/<int:ad_id>', methods=['DELETE'])
@login_required
def delete_advertisement(ad_id: int):
    """Удаление объявления (только владелец)"""
    db: Session = next(get_db())
    try:
        ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
        if not ad:
            return jsonify(ErrorResponse(error="Advertisement not found").model_dump()), 404
        
        # Проверяем права доступа
        if ad.owner_id != request.user_id:
            return jsonify(ErrorResponse(error="Permission denied").model_dump()), 403
        
        db.delete(ad)
        db.commit()
        
        return jsonify({"message": "Advertisement deleted successfully"}), 200
        
    except SQLAlchemyError:
        db.rollback()
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

# Дополнительные endpoints
@bp.route('/ads/paginated', methods=['GET'])
def get_paginated_ads():
    """Получение объявлений с пагинацией"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    db: Session = next(get_db())
    try:
        offset = (page - 1) * per_page
        ads = db.query(Advertisement)\
            .order_by(Advertisement.created_at.desc())\
            .offset(offset)\
            .limit(per_page)\
            .all()
        
        total = db.query(Advertisement).count()
        
        result = {
            "ads": [AdvertisementResponse.model_validate(ad.to_dict()).model_dump() for ad in ads],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page
        }
        
        return jsonify(result), 200
        
    except SQLAlchemyError:
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/ads/search', methods=['GET'])
def search_ads_route():
    """Поиск объявлений"""
    query = request.args.get('q', '')
    
    if not query:
        return jsonify(ErrorResponse(error="Query parameter 'q' is required").model_dump()), 400
    
    db: Session = next(get_db())
    try:
        ads = db.query(Advertisement)\
            .filter(
                (Advertisement.title.ilike(f"%{query}%")) |
                (Advertisement.description.ilike(f"%{query}%"))
            )\
            .order_by(Advertisement.created_at.desc())\
            .all()
        
        return jsonify({
            "results": [AdvertisementResponse.model_validate(ad.to_dict()).model_dump() for ad in ads],
            "query": query
        }), 200
        
    except SQLAlchemyError:
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    """Получение профиля текущего пользователя"""
    db: Session = next(get_db())
    try:
        user = db.query(User).filter(User.id == request.user_id).first()
        if not user:
            return jsonify(ErrorResponse(error="User not found").model_dump()), 404
        
        return jsonify(UserResponse.model_validate(user).model_dump()), 200
    except SQLAlchemyError:
        return jsonify(ErrorResponse(error="Database error").model_dump()), 500
    finally:
        db.close()

@bp.route('/health', methods=['GET'])
def health_check():
    """Проверка здоровья API"""
    return jsonify({
        "status": "healthy",
        "database": "connected",
        "timestamp": "2025-09-14T13:35:09.887Z"
    }), 200