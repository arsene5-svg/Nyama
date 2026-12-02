from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy import func

from app import db
from app.models.product import Product
from app.models.restaurant import Restaurant
from app.models.review import Review
from app.security import login_required

restaurants_bp = Blueprint("restaurants", __name__, url_prefix="/restaurants")


@restaurants_bp.get("/")
def index():
    query = Restaurant.query
    search = request.args.get("q", "").strip()
    cuisine = request.args.get("cuisine", "").strip()

    if search:
        term = f"%{search}%"
        query = query.filter(
            db.or_(
                Restaurant.name.ilike(term),
                Restaurant.cuisine.ilike(term),
                Restaurant.address.ilike(term),
            )
        )
    if cuisine:
        query = query.filter(Restaurant.cuisine == cuisine)

    restaurants = query.order_by(
        Restaurant.is_featured.desc(), Restaurant.name.asc()
    ).all()
    cuisines = [
        row[0]
        for row in db.session.query(Restaurant.cuisine)
        .distinct()
        .order_by(Restaurant.cuisine)
        .all()
    ]
    return render_template(
        "restaurants.html",
        restaurants=restaurants,
        search=search,
        selected_cuisine=cuisine,
        cuisines=cuisines,
    )


@restaurants_bp.get("/<int:restaurant_id>")
def detail(restaurant_id):
    restaurant = db.get_or_404(Restaurant, restaurant_id)
    products = (
        Product.query.filter_by(restaurant_id=restaurant.id, is_available=True)
        .order_by(Product.category, Product.name)
        .all()
    )
    reviews = (
        Review.query.filter_by(restaurant_id=restaurant.id)
        .order_by(Review.created_at.desc())
        .all()
    )
    average_rating = db.session.query(func.avg(Review.rating)).filter_by(
        restaurant_id=restaurant.id
    ).scalar()
    own_review = None
    if g.get("user") and g.user.role == "customer":
        own_review = Review.query.filter_by(
            restaurant_id=restaurant.id, user_id=g.user.id
        ).first()

    return render_template(
        "restaurant_detail.html",
        restaurant=restaurant,
        products=products,
        reviews=reviews,
        average_rating=average_rating,
        own_review=own_review,
    )


@restaurants_bp.post("/<int:restaurant_id>/reviews")
@login_required
def save_review(restaurant_id):
    if g.user.role != "customer":
        abort(403)

    restaurant = db.get_or_404(Restaurant, restaurant_id)
    try:
        rating = int(request.form.get("rating", ""))
    except ValueError:
        rating = 0
    comment = request.form.get("comment", "").strip()

    if not 1 <= rating <= 5:
        flash("Choisissez une note de 1 à 5 étoiles.", "error")
    elif not comment or len(comment) > 2000:
        flash("Votre avis doit contenir entre 1 et 2 000 caractères.", "error")
    else:
        review = Review.query.filter_by(
            restaurant_id=restaurant.id, user_id=g.user.id
        ).first()
        if review is None:
            review = Review(
                restaurant_id=restaurant.id,
                user_id=g.user.id,
                rating=rating,
                comment=comment,
            )
            db.session.add(review)
            message = "Votre avis a été publié."
        else:
            review.rating = rating
            review.comment = comment
            message = "Votre avis a été mis à jour."
        db.session.commit()
        flash(message, "success")

    return redirect(url_for("restaurants.detail", restaurant_id=restaurant.id) + "#reviews")


@restaurants_bp.post("/reviews/<int:review_id>/delete")
@login_required
def delete_review(review_id):
    review = db.get_or_404(Review, review_id)
    if g.user.role != "admin" and review.user_id != g.user.id:
        abort(403)

    restaurant_id = review.restaurant_id
    db.session.delete(review)
    db.session.commit()
    flash("L'avis a été supprimé.", "success")
    if g.user.role == "admin":
        return redirect(url_for("dashboard.index"))
    return redirect(url_for("restaurants.detail", restaurant_id=restaurant_id) + "#reviews")
