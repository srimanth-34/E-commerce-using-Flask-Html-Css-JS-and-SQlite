from flask import Blueprint, request, jsonify, redirect, url_for, render_template
from app.extensions import db
from app.models import Cart, Product, User

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")

def _cart_payload(item: Cart):
    """Helper function to format cart item data"""
    return {
        "product_id": item.product_id,
        "product_name": item.product.name,
        "price": float(item.product.price),
        "quantity": item.quantity,
        "line_total": round(float(item.product.price) * item.quantity, 2),
        "image": item.product.image
    }

@cart_bp.route("/<int:user_id>", methods=["GET"])
def get_cart(user_id):
    """Get cart items for a user (API endpoint)"""
    try:
        # Ensure user exists
        user = User.query.get_or_404(user_id)
        items = Cart.query.filter_by(user_id=user_id).all()
        
        payload = [_cart_payload(i) for i in items]
        total = round(sum(i["line_total"] for i in payload), 2)
        
        return jsonify({
            "user_id": user_id, 
            "items": payload, 
            "total": total
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@cart_bp.route("/add", methods=["POST"])
def add_to_cart():
    """Add item to cart (API endpoint)"""
    try:
        data = request.get_json(force=True) or {}
        user_id = data.get("user_id")
        product_id = data.get("product_id")
        quantity = int(data.get("quantity", 1))

        # Validation
        if not (user_id and product_id):
            return jsonify({"error": "user_id and product_id are required"}), 400
        if quantity <= 0:
            return jsonify({"error": "quantity must be > 0"}), 400

        # Validate user & product
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
            
        product = Product.query.get(product_id)
        if not product:
            return jsonify({"error": "Product not found"}), 404

        # Check if item already exists in cart
        existing = Cart.query.filter_by(user_id=user_id, product_id=product_id).first()
        
        if existing:
            # Check stock before updating
            if hasattr(product, 'stock') and existing.quantity + quantity > product.stock:
                return jsonify({
                    "error": "Not enough stock", 
                    "available": product.stock
                }), 400
            existing.quantity += quantity
        else:
            # Check stock for new item
            if hasattr(product, 'stock') and quantity > product.stock:
                return jsonify({
                    "error": "Not enough stock", 
                    "available": product.stock
                }), 400
            
            new_cart_item = Cart(
                user_id=user_id, 
                product_id=product_id, 
                quantity=quantity
            )
            db.session.add(new_cart_item)

        db.session.commit()

        # Return success message
        return jsonify({
            "message": f"{product.name} added to cart successfully!"
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@cart_bp.route("/update", methods=["POST"])
def update_cart():
    """Update cart quantity (HTML form endpoint)"""
    try:
        user_id = int(request.form.get("user_id"))
        product_id = int(request.form.get("product_id"))
        action = request.form.get("action")

        item = Cart.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not item:
            return "Item not in cart", 404

        if action == "increase":
            # Check stock before increasing
            if hasattr(item.product, 'stock') and item.quantity >= item.product.stock:
                return "Not enough stock available", 400
            item.quantity += 1
        elif action == "decrease":
            item.quantity -= 1
            if item.quantity <= 0:
                db.session.delete(item)
        else:
            return "Invalid action", 400

        db.session.commit()
        return redirect(url_for('cart.cart_page'))
        
    except Exception as e:
        db.session.rollback()
        return f"Error updating cart: {str(e)}", 500

@cart_bp.route("/update-quantity", methods=["POST"])
def update_quantity():
    """Update cart quantity (AJAX endpoint)"""
    try:
        data = request.get_json(force=True) or {}
        user_id = data.get("user_id")
        product_id = data.get("product_id")
        action = data.get("action")

        if not (user_id and product_id and action):
            return jsonify({"error": "Missing required parameters"}), 400

        item = Cart.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not item:
            return jsonify({"error": "Item not in cart"}), 404

        old_quantity = item.quantity

        if action == "increase":
            # Check stock before increasing
            if hasattr(item.product, 'stock') and item.quantity >= item.product.stock:
                return jsonify({"error": "Not enough stock available"}), 400
            item.quantity += 1
            message = "Quantity increased"
        elif action == "decrease":
            item.quantity -= 1
            if item.quantity <= 0:
                db.session.delete(item)
                message = "Item removed from cart"
                new_quantity = 0
            else:
                message = "Quantity decreased"
        else:
            return jsonify({"error": "Invalid action"}), 400

        db.session.commit()

        # Calculate new totals
        if item.quantity > 0:
            new_quantity = item.quantity
            item_total = round(float(item.product.price) * item.quantity, 2)
        else:
            new_quantity = 0
            item_total = 0

        return jsonify({
            "message": message,
            "new_quantity": new_quantity,
            "item_total": item_total,
            "product_name": item.product.name if item.quantity > 0 else None
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@cart_bp.route("/remove", methods=["DELETE"])
def remove_from_cart():
    """Remove item from cart (API endpoint)"""
    try:
        data = request.get_json(force=True) or {}
        user_id = data.get("user_id")
        product_id = data.get("product_id")

        if not (user_id and product_id):
            return jsonify({"error": "user_id and product_id are required"}), 400

        item = Cart.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not item:
            return jsonify({"error": "Item not in cart"}), 404

        product_name = item.product.name
        db.session.delete(item)
        db.session.commit()
        
        return jsonify({"message": f"{product_name} removed from cart"})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@cart_bp.route("/clear/<int:user_id>", methods=["POST"])
def clear_cart(user_id):
    """Clear all items from user's cart"""
    try:
        deleted_count = Cart.query.filter_by(user_id=user_id).count()
        Cart.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        return jsonify({"message": f"Cart cleared! {deleted_count} items removed."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@cart_bp.route("/page")
def cart_page():
    """Render cart page with items (HTML endpoint)"""
    try:
        user_id = 1  # Temporary hardcoded user ID
        items = Cart.query.filter_by(user_id=user_id).all()

        enriched_cart = []
        total = 0
        
        for item in items:
            subtotal = round(float(item.product.price) * item.quantity, 2)
            total += subtotal
            enriched_cart.append({
                "product_id": item.product.id,
                "name": item.product.name,
                "image": item.product.image,
                "price": float(item.product.price),
                "quantity": item.quantity,
                "line_total": subtotal
            })

        return render_template(
            "cart.html", 
            cart_items=enriched_cart, 
            total=round(total, 2),
            user_id=user_id
        )
        
    except Exception as e:
        return f"Error loading cart page: {str(e)}", 500

@cart_bp.route("/count/<int:user_id>", methods=["GET"])
def get_cart_count(user_id):
    """Get total number of items in cart"""
    try:
        count = Cart.query.filter_by(user_id=user_id).count()
        return jsonify({"count": count})
    except Exception as e:
        return jsonify({"error": str(e)}), 500