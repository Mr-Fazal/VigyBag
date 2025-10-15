from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from . import db
from .models import MenuItem, CartItem, Order, OrderItem

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
@main_bp.get("/menu")
def menu():
    category = request.args.get("category")
    query = MenuItem.query
    if category:
        query = query.filter_by(category=category)
    items = query.order_by(MenuItem.category, MenuItem.name).all()

    categories = [c[0] for c in db.session.query(MenuItem.category).distinct().all()]
    return render_template("menu.html", items=items, categories=categories, selected_category=category)


@main_bp.post("/cart/add/<int:item_id>")
@login_required
def add_to_cart(item_id: int):
    item = MenuItem.query.get_or_404(item_id)
    cart_item = CartItem.query.filter_by(user_id=current_user.id, menu_item_id=item.id).first()
    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(user_id=current_user.id, menu_item_id=item.id, quantity=1)
        db.session.add(cart_item)
    db.session.commit()
    flash(f"Added {item.name} to cart", "success")
    return redirect(url_for("main.menu"))


@main_bp.get("/cart")
@login_required
def view_cart():
    items = (
        db.session.query(CartItem, MenuItem)
        .join(MenuItem, CartItem.menu_item_id == MenuItem.id)
        .filter(CartItem.user_id == current_user.id)
        .all()
    )
    total = sum(cart.quantity * menu.price for cart, menu in items)
    return render_template("cart.html", items=items, total=total)


@main_bp.post("/cart/update/<int:cart_id>")
@login_required
def update_cart(cart_id: int):
    cart_item = CartItem.query.get_or_404(cart_id)
    if cart_item.user_id != current_user.id:
        flash("Unauthorized", "danger")
        return redirect(url_for("main.view_cart"))
    try:
        quantity = int(request.form.get("quantity", "1"))
        if quantity <= 0:
            db.session.delete(cart_item)
        else:
            cart_item.quantity = quantity
        db.session.commit()
        flash("Cart updated", "success")
    except ValueError:
        flash("Invalid quantity", "warning")
    return redirect(url_for("main.view_cart"))


@main_bp.post("/cart/remove/<int:cart_id>")
@login_required
def remove_cart(cart_id: int):
    cart_item = CartItem.query.get_or_404(cart_id)
    if cart_item.user_id != current_user.id:
        flash("Unauthorized", "danger")
        return redirect(url_for("main.view_cart"))
    db.session.delete(cart_item)
    db.session.commit()
    flash("Item removed", "info")
    return redirect(url_for("main.view_cart"))


@main_bp.post("/checkout")
@login_required
def checkout():
    cart_rows = CartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_rows:
        flash("Your cart is empty", "info")
        return redirect(url_for("main.menu"))

    order = Order(user_id=current_user.id)
    db.session.add(order)
    db.session.flush()  # get order.id

    total = 0.0
    for row in cart_rows:
        menu_item = MenuItem.query.get(row.menu_item_id)
        if not menu_item:
            continue
        line_total = row.quantity * menu_item.price
        total += line_total
        db.session.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=menu_item.id,
                quantity=row.quantity,
                unit_price=menu_item.price,
                name_snapshot=menu_item.name,
            )
        )
        db.session.delete(row)

    order.total = total
    db.session.commit()
    flash("Order placed successfully!", "success")
    return redirect(url_for("main.orders"))


@main_bp.get("/orders")
@login_required
def orders():
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("orders.html", orders=orders)


@main_bp.get("/account")
@login_required
def account():
    return render_template("account.html")
