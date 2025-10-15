from flask import render_template, session
from flask_login import current_user
from . import main_bp


@main_bp.get("/")
def home():
    cart = session.get("cart", {})
    total_items = sum(cart.values()) if isinstance(cart, dict) else 0
    return render_template("home.html", total_items=total_items, user=current_user if current_user.is_authenticated else None)
