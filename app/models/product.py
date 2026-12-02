from app import db


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(
        db.Integer, db.ForeignKey("restaurant.id"), nullable=False, index=True
    )
    name = db.Column(db.String(140), nullable=False)
    category = db.Column(db.String(80), nullable=False, default="Menu")
    description = db.Column(db.Text, nullable=False, default="")
    price = db.Column(db.Numeric(10, 2), nullable=False)
    is_available = db.Column(db.Boolean, nullable=False, default=True)

    restaurant = db.relationship("Restaurant", back_populates="products")
