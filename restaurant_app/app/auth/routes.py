from flask import render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from . import auth_bp
from .forms import LoginForm, RegisterForm
from ..extensions import db
from ..models import User


@auth_bp.get("/login")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    return render_template("auth/login.html")


@auth_bp.post("/login")
def login_post():
    form = LoginForm(
        email=request.form.get("email", "").strip().lower(),
        password=request.form.get("password", ""),
    )
    user = User.query.filter_by(email=form.email).first()
    if not user or not user.check_password(form.password):
        flash("Invalid email or password", "danger")
        return redirect(url_for("auth.login"))

    login_user(user)
    flash("Logged in successfully!", "success")
    return redirect(url_for("main.home"))


@auth_bp.get("/register")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    return render_template("auth/register.html")


@auth_bp.post("/register")
def register_post():
    form = RegisterForm(
        name=request.form.get("name", "").strip(),
        email=request.form.get("email", "").strip().lower(),
        password=request.form.get("password", ""),
        confirm_password=request.form.get("confirm_password", ""),
    )

    if not form.name or not form.email or not form.password:
        flash("Please fill in all fields", "danger")
        return redirect(url_for("auth.register"))

    if form.password != form.confirm_password:
        flash("Passwords do not match", "danger")
        return redirect(url_for("auth.register"))

    if User.query.filter_by(email=form.email).first():
        flash("Email already registered", "danger")
        return redirect(url_for("auth.register"))

    user = User(name=form.name, email=form.email)
    user.set_password(form.password)
    db.session.add(user)
    db.session.commit()

    flash("Account created! Please log in.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out.", "info")
    return redirect(url_for("main.home"))
