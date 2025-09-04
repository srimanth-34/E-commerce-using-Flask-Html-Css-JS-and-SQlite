from flask import Flask
import os
from .extensions import db, migrate


def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///shop.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Import models so migrations see them
    from . import models

    # Register blueprints - import them here to avoid circular imports
    try:
        from .auth import auth_bp
        app.register_blueprint(auth_bp, url_prefix="/auth")
    except ImportError:
        print("Warning: auth blueprint not found")
    
    try:
        from .products.routes import products_bp
        app.register_blueprint(products_bp, url_prefix="/products")
    except ImportError:
        print("Warning: products blueprint not found")
    
    try:
        from .cart.routes import cart_bp
        app.register_blueprint(cart_bp, url_prefix="/cart")
    except ImportError:
        print("Warning: cart blueprint not found")
    
    try:
        from .orders import orders_bp
        app.register_blueprint(orders_bp, url_prefix="/orders")
    except ImportError:
        print("Warning: orders blueprint not found")
    
    try:
        from .payments import payments_bp
        app.register_blueprint(payments_bp, url_prefix="/payments")
    except ImportError:
        print("Warning: payments blueprint not found")

    return app