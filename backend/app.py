import click
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from config import Config
from extensions import db, migrate, jwt
from models import User
from routes.auth import auth_bp
from routes.community import community_bp
from routes.catalog import catalog_bp
from routes.admin import admin_bp

load_dotenv()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    origins = [x.strip() for x in __import__("os").getenv("FRONTEND_ORIGINS", "").split(",") if x.strip()]
    CORS(app, resources={r"/api/*": {"origins": origins or "*"}})

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(community_bp, url_prefix="/api/community")
    app.register_blueprint(catalog_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")

    @app.get("/api/health")
    def health():
        return jsonify(status="ok", service="SSSC API")

    @app.get("/api/health/database")
    def database_health():
        from sqlalchemy import text
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify(status="ok", database="connected"), 200
        except Exception:
            db.session.rollback()
            app.logger.exception("Database health check failed")
            return jsonify(status="error", database="unavailable"), 503

    @app.cli.command("create-admin")
    @click.option("--name", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option()
    def create_admin(name, email, password):
        """Create the first administrator account from the server terminal."""
        email = email.strip().lower()
        if User.query.filter_by(email=email).first():
            raise click.ClickException("An account with this email already exists.")
        user = User(full_name=name.strip(), email=email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Administrator account created for {email}")

    return app

app = create_app()
