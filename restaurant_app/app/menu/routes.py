from flask import render_template, request, redirect, url_for, session, flash
from flask_login import login_required
from ..models import MenuCategory, MenuItem
from ..extensions import db
from . import menu_bp


def _get_cart():
    return session.setdefault("cart", {})


def _save_cart(cart):
    session["cart"] = cart
    session.modified = True


@menu_bp.get("")
@menu_bp.get("/")
def list_menu():
    categories = MenuCategory.query.order_by(MenuCategory.name).all()
    return render_template("menu.html", categories=categories)


@menu_bp.post("/add/<int:item_id>")
def add_to_cart(item_id: int):
    item = MenuItem.query.get_or_404(item_id)
    if not item.is_available:
        flash("Item not available", "warning")
        return redirect(url_for("menu.list_menu"))

    cart = _get_cart()
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    _save_cart(cart)
    flash(f"Added {item.name} to cart", "success")
    return redirect(url_for("menu.list_menu"))


@menu_bp.get("/cart")
def view_cart():
    cart = _get_cart()
    item_ids = [int(k) for k in cart.keys()]
    items = MenuItem.query.filter(MenuItem.id.in_(item_ids)).all() if item_ids else []
    items_map = {item.id: item for item in items}

    lines = []
    total = 0.0
    for item_id_str, quantity in cart.items():
        item_id = int(item_id_str)
        item = items_map.get(item_id)
        if not item:
            continue
        line_total = item.price * quantity
        lines.append({"item": item, "quantity": quantity, "line_total": line_total})
        total += line_total

    return render_template("cart.html", lines=lines, total=total)


@menu_bp.post("/cart/update")
def update_cart():
    cart = _get_cart()
    for key, value in request.form.items():
        if key.startswith("qty_"):
            item_id = key.split("_", 1)[1]
            try:
                qty = int(value)
            except ValueError:
                qty = 1
            if qty <= 0:
                cart.pop(item_id, None)
            else:
                cart[item_id] = qty
    _save_cart(cart)
    flash("Cart updated", "info")
    return redirect(url_for("menu.view_cart"))


@menu_bp.post("/cart/clear")
def clear_cart():
    session["cart"] = {}
    session.modified = True
    flash("Cart cleared", "info")
    return redirect(url_for("menu.view_cart"))
