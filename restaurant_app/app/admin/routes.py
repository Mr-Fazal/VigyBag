from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import MenuCategory, MenuItem
from ..extensions import db
from . import admin_bp


def admin_required(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Admin access required", "danger")
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)

    return wrapper


@admin_bp.get("/")
@login_required
@admin_required
def dashboard():
    categories = MenuCategory.query.order_by(MenuCategory.name).all()
    items = MenuItem.query.order_by(MenuItem.name).all()
    return render_template("admin.html", categories=categories, items=items)


@admin_bp.post("/category")
@login_required
@admin_required
def create_category():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Category name required", "danger")
        return redirect(url_for("admin.dashboard"))
    if MenuCategory.query.filter_by(name=name).first():
        flash("Category already exists", "warning")
        return redirect(url_for("admin.dashboard"))
    db.session.add(MenuCategory(name=name))
    db.session.commit()
    flash("Category created", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.post("/item")
@login_required
@admin_required
def create_item():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    price = request.form.get("price", "0").strip()
    category_id = request.form.get("category_id")
    is_available = request.form.get("is_available") == "on"

    if not name or not price or not category_id:
        flash("Name, price and category are required", "danger")
        return redirect(url_for("admin.dashboard"))

    try:
        price = float(price)
    except ValueError:
        flash("Invalid price", "danger")
        return redirect(url_for("admin.dashboard"))

    item = MenuItem(name=name, description=description, price=price, category_id=int(category_id), is_available=is_available)
    db.session.add(item)
    db.session.commit()
    flash("Item created", "success")
    return redirect(url_for("admin.dashboard"))
