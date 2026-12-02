import unittest

from app import create_app, db
from app.models.restaurant import Restaurant
from app.models.review import Review
from app.models.user import User


class NyamaWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def register(self, name, email, role):
        return self.client.post(
            "/auth/register",
            data={
                "name": name,
                "email": email,
                "password": "secure-password",
                "role": role,
            },
            follow_redirects=True,
        )

    def create_restaurant(self, name="Test Restaurant"):
        response = self.client.post(
            "/dashboard/restaurants",
            data={
                "name": name,
                "cuisine": "Local",
                "address": "10 Test Street",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            return Restaurant.query.filter_by(name=name).one().id

    def test_restaurateur_can_manage_multiple_restaurants_and_products(self):
        self.assertEqual(
            self.register("Owner", "owner@example.test", "restaurateur").status_code,
            200,
        )
        first_id = self.create_restaurant()
        second_id = self.create_restaurant("Second Restaurant")

        response = self.client.post(
            f"/products/restaurants/{first_id}",
            data={"name": "Daily Plate", "category": "Lunch", "price": "12.50"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            from app.models.product import Product

            product_id = Product.query.one().id
        response = self.client.post(
            f"/products/{product_id}/update",
            data={"name": "Updated Plate", "category": "Dinner", "price": "14.00"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Updated Plate", self.client.get(f"/restaurants/{first_id}").data)
        self.assertEqual(self.client.get(f"/restaurants/{second_id}").status_code, 200)

    def test_customer_can_update_one_review_and_cannot_manage_products(self):
        self.register("Owner", "owner@example.test", "restaurateur")
        restaurant_id = self.create_restaurant()
        self.client.post("/auth/logout")
        self.register("Customer", "customer@example.test", "customer")

        for rating, comment in ((5, "First review"), (4, "Updated review")):
            response = self.client.post(
                f"/restaurants/{restaurant_id}/reviews",
                data={"rating": str(rating), "comment": comment},
                follow_redirects=True,
            )
            self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            self.assertEqual(Review.query.count(), 1)
            self.assertEqual(Review.query.one().rating, 4)

        response = self.client.post(
            f"/products/restaurants/{restaurant_id}",
            data={"name": "Not allowed", "price": "1"},
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_can_feature_restaurant_and_csrf_is_required(self):
        with self.app.app_context():
            owner = User(name="Owner", email="owner@example.test", role="restaurateur")
            owner.set_password("secure-password")
            admin = User(name="Admin", email="admin@example.test", role="admin")
            admin.set_password("secure-password")
            db.session.add_all([owner, admin])
            db.session.flush()
            restaurant = Restaurant(
                owner_id=owner.id,
                name="Featured Restaurant",
                cuisine="Local",
                address="10 Test Street",
            )
            db.session.add(restaurant)
            db.session.commit()
            admin_id = admin.id
            restaurant_id = restaurant.id

        with self.client.session_transaction() as session:
            session["user_id"] = admin_id
        self.assertEqual(self.client.get("/dashboard/").status_code, 200)
        response = self.client.post(
            f"/dashboard/restaurants/{restaurant_id}/featured",
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            self.assertTrue(db.session.get(Restaurant, restaurant_id).is_featured)

        csrf_app = create_app(
            {"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"}
        )
        self.assertEqual(
            csrf_app.test_client().post("/auth/register", data={}).status_code,
            400,
        )


if __name__ == "__main__":
    unittest.main()
