from __future__ import annotations
from . import create_app, db
from .models import MenuItem

SEED_ITEMS = [
    {"name": "Margherita Pizza", "description": "Classic cheese & tomato", "price": 8.5, "category": "Pizza"},
    {"name": "Pepperoni Pizza", "description": "Pepperoni & mozzarella", "price": 9.5, "category": "Pizza"},
    {"name": "Veggie Burger", "description": "Grilled veggie patty", "price": 7.9, "category": "Burgers"},
    {"name": "Chicken Burger", "description": "Crispy chicken fillet", "price": 8.9, "category": "Burgers"},
    {"name": "Caesar Salad", "description": "Romaine, croutons, parmesan", "price": 6.5, "category": "Salads"},
    {"name": "Greek Salad", "description": "Feta, olives, cucumber", "price": 6.7, "category": "Salads"},
    {"name": "Pasta Alfredo", "description": "Creamy alfredo sauce", "price": 10.0, "category": "Pasta"},
    {"name": "Pasta Arrabbiata", "description": "Spicy tomato sauce", "price": 9.2, "category": "Pasta"},
    {"name": "French Fries", "description": "Crispy & golden", "price": 3.5, "category": "Sides"},
    {"name": "Garlic Bread", "description": "Toasted garlic butter", "price": 3.0, "category": "Sides"},
    {"name": "Coke", "description": "Chilled can", "price": 1.5, "category": "Drinks"},
    {"name": "Lemonade", "description": "Fresh & tangy", "price": 1.8, "category": "Drinks"},
]


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()
        if db.session.query(MenuItem).count() == 0:
            for item in SEED_ITEMS:
                db.session.add(MenuItem(**item))
            db.session.commit()
            print(f"Seeded {len(SEED_ITEMS)} menu items.")
        else:
            print("Menu already seeded.")


if __name__ == "__main__":
    seed()
