from app import create_app, db
from flask import render_template, redirect, url_for
from app.models import Product, Cart

app = create_app()

# ---------------- Frontend Routes ---------------- #
@app.route("/")
def home():
    products = Product.query.all()
    
    # TODO: replace with session['user_id'] once auth is ready
    user_id = 1  
    cart_count = Cart.query.filter_by(user_id=user_id).count()
    
    return render_template("index.html", products=products, cart_count=cart_count)

@app.route("/cart-page")
def cart_page():
    """Redirect to the proper cart page route (handled by cart blueprint)"""
    return redirect(url_for("cart.cart_page"))

@app.route("/checkout")
def checkout():
    return render_template("checkout.html")

@app.route("/payment")
def payment():
    return render_template("payment.html")

# ---------------- Error Handlers ---------------- #
@app.errorhandler(404)
def not_found(error):
    return {"error": "Not found"}, 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return {"error": "Internal server error"}, 500

if __name__ == "__main__":
    # ⚠️ Use Flask-Migrate instead of db.create_all()
    # Run: flask db upgrade   to apply migrations
    app.run(debug=True)
