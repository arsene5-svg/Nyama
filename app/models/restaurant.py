from app import db


class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    name = db.Column(db.String(140), nullable=False)
    cuisine = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(40), nullable=False, default="")
    cover_image = db.Column(db.String(500), nullable=False, default="")
    is_featured = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    owner = db.relationship("User", back_populates="restaurants")
    products = db.relationship(
        "Product", back_populates="restaurant", cascade="all, delete-orphan"
    )
    reviews = db.relationship(
        "Review", back_populates="restaurant", cascade="all, delete-orphan"
    )
