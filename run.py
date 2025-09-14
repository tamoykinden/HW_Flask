from app import create_app

# Создаем приложение
app = create_app()

if __name__ == '__main__':
    # Запускаем сервер в режиме отладки
    print("Запуск Flask приложения с чистым SQLAlchemy...")
    print("SQL запросы будут отображаться в консоли (echo=True)")
    app.run(debug=True, host='0.0.0.0', port=5001)