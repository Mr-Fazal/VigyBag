from flask import render_template, redirect, url_for, session, flash
from flask_login import login_required, current_user
from ..models import MenuItem, Order, OrderItem
from ..extensions import db
from . import orders_bp


@orders_bp.post("/checkout")
@login_required
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("Your cart is empty", "warning")
        return redirect(url_for("menu.view_cart"))

    item_ids = [int(k) for k in cart.keys()]
    items = MenuItem.query.filter(MenuItem.id.in_(item_ids)).all()
    items_map = {item.id: item for item in items}

    order = Order(user_id=current_user.id, status="placed", total_amount=0.0)
    db.session.add(order)
    total = 0.0

    for item_id_str, quantity in cart.items():
        item_id = int(item_id_str)
        item = items_map.get(item_id)
        if not item or not item.is_available:
            continue
        line_total = item.price * quantity
        total += line_total
        db.session.add(OrderItem(order=order, menu_item=item, quantity=quantity, unit_price=item.price))

    order.total_amount = round(total, 2)
    db.session.commit()

    session["cart"] = {}
    session.modified = True

    flash("Order placed successfully!", "success")
    return redirect(url_for("orders.history"))


@orders_bp.get("/history")
@login_required
def history():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("orders.html", orders=orders)
