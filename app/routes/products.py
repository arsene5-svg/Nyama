from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, flash, g, redirect, request, url_for

from app import db
from app.models.product import Product
from app.models.restaurant import Restaurant
from app.security import login_required

products_bp = Blueprint("products", __name__, url_prefix="/products")


def _require_restaurant_owner(restaurant):
    if g.user.role != "admin" and restaurant.owner_id != g.user.id:
        abort(403)


@products_bp.post("/restaurants/<int:restaurant_id>")
@login_required
def create(restaurant_id):
    restaurant = db.get_or_404(Restaurant, restaurant_id)
    _require_restaurant_owner(restaurant)

    name = request.form.get("name", "").strip()
    category = request.form.get("category", "Menu").strip() or "Menu"
    description = request.form.get("description", "").strip()
    try:
        price = Decimal(request.form.get("price", "").replace(",", "."))
    except (InvalidOperation, ValueError):
        price = Decimal("-1")

    if not name or len(name) > 140 or len(category) > 80:
        flash("Le nom du produit et sa catégorie sont obligatoires.", "error")
    elif price < 0 or price > Decimal("99999999.99"):
        flash("Saisissez un prix valide et positif.", "error")
    else:
        product = Product(
            restaurant_id=restaurant.id,
            name=name,
            category=category,
            description=description,
            price=price,
        )
        db.session.add(product)
        db.session.commit()
        flash("Le produit a été ajouté.", "success")
    return redirect(url_for("dashboard.index"))


@products_bp.post("/<int:product_id>/update")
@login_required
def update(product_id):
    product = db.get_or_404(Product, product_id)
    _require_restaurant_owner(product.restaurant)

    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip() or "Menu"
    description = request.form.get("description", "").strip()
    try:
        price = Decimal(request.form.get("price", "").replace(",", "."))
    except (InvalidOperation, ValueError):
        price = Decimal("-1")

    if not name or len(name) > 140 or len(category) > 80:
        flash("Le nom du produit et sa catégorie sont obligatoires.", "error")
    elif price < 0 or price > Decimal("99999999.99"):
        flash("Saisissez un prix valide et positif.", "error")
    else:
        product.name = name
        product.category = category
        product.description = description
        product.price = price
        db.session.commit()
        flash("Le produit a été mis à jour.", "success")
    return redirect(url_for("dashboard.index"))


@products_bp.post("/<int:product_id>/availability")
@login_required
def toggle_availability(product_id):
    product = db.get_or_404(Product, product_id)
    _require_restaurant_owner(product.restaurant)
    product.is_available = not product.is_available
    db.session.commit()
    flash("La disponibilité du produit a été mise à jour.", "success")
    return redirect(url_for("dashboard.index"))


@products_bp.post("/<int:product_id>/delete")
@login_required
def delete(product_id):
    product = db.get_or_404(Product, product_id)
    _require_restaurant_owner(product.restaurant)
    db.session.delete(product)
    db.session.commit()
    flash("Le produit a été supprimé.", "success")
    return redirect(url_for("dashboard.index"))
