from flask import Blueprint, render_template

from app.models.restaurant import Restaurant

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    featured = (
        Restaurant.query.filter_by(is_featured=True)
        .order_by(Restaurant.created_at.desc())
        .limit(3)
        .all()
    )
    if not featured:
        featured = Restaurant.query.order_by(Restaurant.created_at.desc()).limit(3).all()

    recent = (
        Restaurant.query.order_by(Restaurant.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template("index.html", featured=featured, recent=recent)
