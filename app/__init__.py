import os
import secrets

from flask import Flask, abort, g, session
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object("config.Config")
    if test_config:
        app.config.update(test_config)

    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass
    db.init_app(app)

    from app.models.order import Order
    from app.models.product import Product
    from app.models.restaurant import Restaurant
    from app.models.review import Review
    from app.models.user import User

    @app.before_request
    def load_user():
        user_id = session.get("user_id")
        g.user = db.session.get(User, user_id) if user_id else None

        if app.config.get("WTF_CSRF_ENABLED", True) and app.config.get("CSRF_ENABLED", True):
            from flask import request

            if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
                submitted = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
                expected = session.get("_csrf_token")
                if not expected or not submitted or not secrets.compare_digest(expected, submitted):
                    abort(400, description="Jeton de sécurité invalide. Rechargez la page et réessayez.")

    @app.context_processor
    def inject_template_values():
        def csrf_token():
            token = session.get("_csrf_token")
            if token is None:
                token = secrets.token_urlsafe(32)
                session["_csrf_token"] = token
            return token

        from datetime import date

        return {
            "current_user": g.get("user"),
            "csrf_token": csrf_token,
            "current_year": date.today().year,
        }

    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.main import main_bp
    from app.routes.products import products_bp
    from app.routes.restaurants import restaurants_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(restaurants_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(dashboard_bp)

    import click

    @app.cli.command("create-admin")
    @click.option("--email", prompt=True)
    @click.option("--name", prompt=True)
    @click.password_option(confirmation_prompt=True)
    def create_admin(email, name, password):
        """Create an administrator account from the command line."""
        normalized_email = email.strip().lower()
        if User.query.filter_by(email=normalized_email).first():
            raise click.ClickException("Cette adresse courriel est déjà utilisée.")
        if len(password) < 8:
            raise click.ClickException("Le mot de passe doit contenir au moins 8 caractères.")

        user = User(name=name.strip(), email=normalized_email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo("Compte administrateur créé.")

    with app.app_context():
        db.create_all()

    return app
