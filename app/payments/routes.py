from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Order, Payment
import random

payments_bp = Blueprint("payments", __name__)

@payments_bp.route("/pay", methods=["POST"])
def pay():
    """
    JSON:
    {
      "order_id": 123,
      "amount": 199.99,            # optional; defaults to order.total
      "mode": "always_success"     # or "random"
    }
    """
    data = request.get_json(force=True) or {}
    order_id = data.get("order_id")
    amount = data.get("amount")
    mode = data.get("mode", "always_success")

    if not order_id:
        return jsonify({"error": "order_id is required"}), 400

    order = Order.query.get_or_404(order_id)

    if order.status == "paid":
        return jsonify({"error": "Order already paid"}), 400

    if amount is None:
        amount = order.total

    # Simulate gateway result
    if mode == "random":
        status = "success" if random.random() >= 0.3 else "failure"  # 70% success
    else:
        status = "success"

    payment = Payment(order_id=order.id, amount=amount, status=status)
    db.session.add(payment)

    if status == "success":
        order.status = "paid"

    db.session.commit()

    return jsonify({
        "message": "Payment processed",
        "payment": {
            "id": payment.id,
            "order_id": payment.order_id,
            "amount": payment.amount,
            "status": payment.status,
            "created_at": payment.created_at.isoformat()
        },
        "order": {"id": order.id, "status": order.status}
    }), 201

@payments_bp.route("/<int:payment_id>", methods=["GET"])
def payment_detail(payment_id):
    p = Payment.query.get_or_404(payment_id)
    return jsonify({
        "id": p.id,
        "order_id": p.order_id,
        "amount": p.amount,
        "status": p.status,
        "created_at": p.created_at.isoformat()
    })
