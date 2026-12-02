from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.models.restaurant import Restaurant
from app.models.review import Review
from app.models.user import User
from app.security import login_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.get("/")
@login_required
def index():
    if g.user.role == "customer":
        reviews = (
            Review.query.filter_by(user_id=g.user.id)
            .order_by(Review.created_at.desc())
            .all()
        )
        return render_template("dashboard.html", reviews=reviews)

    if g.user.role == "restaurateur":
        restaurants = Restaurant.query.filter_by(owner_id=g.user.id).all()
        return render_template("dashboard.html", restaurants=restaurants)

    if g.user.role == "admin":
        users = User.query.order_by(User.created_at.desc()).all()
        restaurants = Restaurant.query.order_by(Restaurant.created_at.desc()).all()
        reviews = Review.query.order_by(Review.created_at.desc()).all()
        return render_template(
            "dashboard.html", users=users, restaurants=restaurants, reviews=reviews
        )

    abort(403)


@dashboard_bp.post("/restaurants")
@login_required
def create_restaurant():
    if g.user.role != "restaurateur":
        abort(403)

    name = request.form.get("name", "").strip()
    cuisine = request.form.get("cuisine", "").strip()
    address = request.form.get("address", "").strip()
    description = request.form.get("description", "").strip()
    phone = request.form.get("phone", "").strip()
    cover_image = request.form.get("cover_image", "").strip()

    if not name or not cuisine or not address:
        flash("Le nom, le type de cuisine et l'adresse sont obligatoires.", "error")
    elif len(name) > 140 or len(cuisine) > 80 or len(address) > 255 or len(phone) > 40:
        flash("Un des champs dépasse la longueur autorisée.", "error")
    elif cover_image and not cover_image.startswith(("https://", "http://")):
        flash("L'image de couverture doit utiliser une adresse HTTP ou HTTPS.", "error")
    else:
        restaurant = Restaurant(
            owner_id=g.user.id,
            name=name,
            cuisine=cuisine,
            address=address,
            description=description,
            phone=phone,
            cover_image=cover_image,
        )
        db.session.add(restaurant)
        db.session.commit()
        flash("Votre établissement a été créé.", "success")
        return redirect(url_for("dashboard.index"))

    return redirect(url_for("dashboard.index"))


@dashboard_bp.post("/profile")
@login_required
def update_profile():
    name = request.form.get("name", "").strip()
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")

    if not name or len(name) > 100:
        flash("Le nom doit contenir entre 1 et 100 caractères.", "error")
    elif new_password and (
        len(new_password) < 8
        or len(new_password) > 256
        or not current_password
        or not g.user.check_password(current_password)
    ):
        flash(
            "Pour changer votre mot de passe, saisissez votre mot de passe actuel et un nouveau mot de passe de 8 à 256 caractères.",
            "error",
        )
    else:
        g.user.name = name
        if new_password:
            g.user.set_password(new_password)
        db.session.commit()
        flash("Votre compte a été mis à jour.", "success")
    return redirect(url_for("dashboard.index"))


@dashboard_bp.post("/restaurants/<int:restaurant_id>")
@login_required
def update_restaurant(restaurant_id):
    restaurant = db.get_or_404(Restaurant, restaurant_id)
    if g.user.role != "admin" and restaurant.owner_id != g.user.id:
        abort(403)

    restaurant.name = request.form.get("name", "").strip()
    restaurant.cuisine = request.form.get("cuisine", "").strip()
    restaurant.address = request.form.get("address", "").strip()
    restaurant.description = request.form.get("description", "").strip()
    restaurant.phone = request.form.get("phone", "").strip()
    cover_image = request.form.get("cover_image", "").strip()

    if not restaurant.name or not restaurant.cuisine or not restaurant.address:
        flash("Le nom, le type de cuisine et l'adresse sont obligatoires.", "error")
    elif cover_image and not cover_image.startswith(("https://", "http://")):
        flash("L'image de couverture doit utiliser une adresse HTTP ou HTTPS.", "error")
    else:
        restaurant.cover_image = cover_image
        db.session.commit()
        flash("Les informations de l'établissement ont été mises à jour.", "success")
    return redirect(url_for("dashboard.index"))


@dashboard_bp.post("/restaurants/<int:restaurant_id>/featured")
@login_required
def toggle_featured(restaurant_id):
    if g.user.role != "admin":
        abort(403)
    restaurant = db.get_or_404(Restaurant, restaurant_id)
    restaurant.is_featured = not restaurant.is_featured
    db.session.commit()
    flash("La mise en avant de l'établissement a été modifiée.", "success")
    return redirect(url_for("dashboard.index"))


@dashboard_bp.post("/users/<int:user_id>/role")
@login_required
def update_user_role(user_id):
    if g.user.role != "admin":
        abort(403)
    user = db.get_or_404(User, user_id)
    role = request.form.get("role", "")
    if role not in {"customer", "restaurateur", "admin"}:
        flash("Le rôle indiqué n'est pas valide.", "error")
    elif user.id == g.user.id and role != "admin":
        flash("Vous ne pouvez pas retirer votre propre rôle administrateur.", "error")
    else:
        user.role = role
        db.session.commit()
        flash("Le rôle du compte a été mis à jour.", "success")
    return redirect(url_for("dashboard.index"))
