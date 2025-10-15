from pathlib import Path
from flask import Flask
from .config import Config
from .extensions import db, login_manager


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    # Base config
    app.config.from_object(Config)

    # Ensure instance folder exists
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    # Configure database in instance path
    database_path = Path(app.instance_path) / "restaurant.sqlite3"
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{database_path.as_posix()}"

    # Override with test config if provided
    if test_config:
        app.config.update(test_config)

    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .menu.routes import menu_bp
    from .orders.routes import orders_bp
    from .admin.routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)

    # CLI command to init DB and seed
    @app.cli.command("init-db")
    def init_db_command():
        from . import models  # ensure models are imported
        db.create_all()
        seed_database()
        print("Initialized the database and seeded data.")

    return app


def seed_database():
    from .models import MenuCategory, MenuItem

    if MenuItem.query.first():
        return

    categories = [
        ("Starters", [
            ("Garlic Bread", "Toasted bread with garlic and herbs", 3.99),
            ("Tomato Soup", "Creamy tomato soup with basil", 4.49),
        ]),
        ("Mains", [
            ("Margherita Pizza", "Classic pizza with mozzarella and basil", 9.99),
            ("Grilled Chicken", "Served with veggies and mashed potatoes", 12.49),
        ]),
        ("Desserts", [
            ("Chocolate Brownie", "Warm brownie with vanilla ice cream", 5.99),
            ("Cheesecake", "Classic New York style", 6.49),
        ]),
        ("Drinks", [
            ("Coke", "Chilled 330ml can", 1.99),
            ("Orange Juice", "Freshly squeezed", 2.99),
        ]),
    ]

    for category_name, items in categories:
        category = MenuCategory(name=category_name)
        db.session.add(category)
        for name, description, price in items:
            db.session.add(MenuItem(
                name=name,
                description=description,
                price=price,
                category=category,
                is_available=True,
            ))
    db.session.commit()
