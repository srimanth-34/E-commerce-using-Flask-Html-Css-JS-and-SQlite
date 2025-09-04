from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Cart, Order, Product, User
from sqlalchemy.exc import IntegrityError

orders_bp = Blueprint("orders", __name__)

@orders_bp.route("/checkout", methods=["POST"])
def checkout():
    """
    JSON: { "user_id": 1 }
    Creates an order from the user's cart:
      - validates stock
      - calculates total
      - reduces product stock
      - clears cart
      - creates order with status 'pending'
    """
    data = request.get_json(force=True) or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id is required"}), 400

    # Ensure user exists
    User.query.get_or_404(user_id)

    items = Cart.query.filter_by(user_id=user_id).all()
    if not items:
        return jsonify({"error": "Cart is empty"}), 400

    # Validate stock
    insufficient = []
    for i in items:
        if i.quantity > i.product.stock:
            insufficient.append({
                "product_id": i.product_id,
                "requested": i.quantity,
                "available": i.product.stock
            })
    if insufficient:
        return jsonify({"error": "Insufficient stock", "details": insufficient}), 400

    # Compute total
    total = round(sum(i.product.price * i.quantity for i in items), 2)

    # Create order
    order = Order(user_id=user_id, total=total, status="pending")
    db.session.add(order)
    db.session.flush()  # get order.id

    # Reduce stock and clear cart
    try:
        for i in items:
            prod = Product.query.get(i.product_id)
            prod.stock -= i.quantity
            db.session.delete(i)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Checkout failed"}), 500

    return jsonify({
        "message": "Order created",
        "order": {"id": order.id, "user_id": order.user_id, "total": order.total, "status": order.status}
    }), 201

@orders_bp.route("/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = Order.query.get_or_404(order_id)
    return jsonify({
        "id": order.id,
        "user_id": order.user_id,
        "total": order.total,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "payments": [{
            "id": p.id,
            "amount": p.amount,
            "status": p.status,
            "created_at": p.created_at.isoformat()
        } for p in order.payments]
    })
