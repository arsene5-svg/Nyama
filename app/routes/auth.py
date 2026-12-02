import re
from urllib.parse import urlparse

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy.exc import IntegrityError

from app import db
from app.models.user import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.get("user"):
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "customer")

        if not name or len(name) > 100 or len(email) > 255 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            flash("Veuillez renseigner un nom et une adresse courriel valides.", "error")
        elif role not in {"customer", "restaurateur"}:
            flash("Le type de compte sélectionné n'est pas valide.", "error")
        elif len(password) < 8 or len(password) > 256:
            flash("Le mot de passe doit contenir entre 8 et 256 caractères.", "error")
        elif User.query.filter_by(email=email).first():
            flash("Cette adresse courriel est déjà utilisée.", "error")
        else:
            user = User(name=name, email=email, role=role)
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("Cette adresse courriel est déjà utilisée.", "error")
            else:
                session.clear()
                session["user_id"] = user.id
                flash("Votre compte a été créé.", "success")
                return redirect(url_for("dashboard.index"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user"):
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user is None or not user.check_password(password):
            flash("Adresse courriel ou mot de passe incorrect.", "error")
        else:
            session.clear()
            session["user_id"] = user.id
            flash("Heureux de vous revoir.", "success")
            target = request.args.get("next", "")
            if (
                target.startswith("/")
                and not target.startswith("//")
                and "\\" not in target
                and not urlparse(target).netloc
            ):
                return redirect(target)
            return redirect(url_for("dashboard.index"))

    return render_template("login.html")


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("Vous êtes déconnecté.", "success")
    return redirect(url_for("main.index"))
