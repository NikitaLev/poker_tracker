import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    # Путь к БД теперь будет указывать на папку app
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'app', 'poker.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False