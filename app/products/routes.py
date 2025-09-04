# app/products/routes.py
from flask import Blueprint, render_template, request, jsonify
from app.extensions import db
from app.models import Product

products_bp = Blueprint("products", __name__)

@products_bp.route("/", methods=["GET"])
def list_products_api():
    """Return products JSON (API)"""
    q = request.args.get("q", type=str)
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=20, type=int)
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)

    query = Product.query
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    items = [{
        "id": p.id,
        "name": p.name,
        "price": p.price,
        "stock": p.stock,
        "description": p.description,
        "image": p.image
    } for p in pagination.items]

    return jsonify({
        "items": items,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages
    })


# 👇 Add this route for your home page
@products_bp.route("/page", methods=["GET"])
def products_page():
    """Render index.html with products"""
    products = Product.query.all()
    return render_template("index.html", products=products, cart_count=0)
