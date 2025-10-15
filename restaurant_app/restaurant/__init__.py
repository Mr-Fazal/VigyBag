import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user

# Global extensions
db = SQLAlchemy()
login_manager = LoginManager()


def create_app(test_config: dict | None = None):
    app = Flask(__name__, instance_relative_config=False)

    # Basic config (override via environment variables for production)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///restaurant.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # Register blueprints and create tables
    with app.app_context():
        from . import models  # noqa: F401
        from .auth import auth_bp
        from .main import main_bp

        db.create_all()
        app.register_blueprint(auth_bp)
        app.register_blueprint(main_bp)

        @login_manager.user_loader
        def load_user(user_id: str):
            from .models import User

            try:
                return User.query.get(int(user_id))
            except Exception:
                return None

        @app.context_processor
        def inject_cart_count():
            from .models import CartItem

            if current_user.is_authenticated:
                count = (
                    db.session.query(db.func.coalesce(db.func.sum(CartItem.quantity), 0))
                    .filter(CartItem.user_id == current_user.id)
                    .scalar()
                    or 0
                )
            else:
                count = 0
            return {"cart_count": int(count)}

    return app
