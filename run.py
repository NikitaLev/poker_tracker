from app import create_app, db
from app import models # Важно импортировать модели до create_all

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Создаст БД в папке app
    app.run(debug=True)