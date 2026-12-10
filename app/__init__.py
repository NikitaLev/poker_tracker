from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    # Импортируем и регистрируем блюпринты (маршруты)
    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    from app.routes.hand_notes import bp as hand_notes_bp
    app.register_blueprint(hand_notes_bp)

    from app.routes.analytics import bp as analytics_bp
    app.register_blueprint(analytics_bp) 

    return app