# app.py: Main entry point for TimeZone Premium Watch Store Flask application.

import os
from flask import Flask, session, g
from routes import auth_bp, main_bp, store_bp, cart_bp, admin_bp
from models.db_utils import query_db

app = Flask(__name__)
app.secret_key = os.urandom(24) # Secure random key for session encryption

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)
app.register_blueprint(store_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(admin_bp)

@app.context_processor
def inject_badge_counts():
    """
    Context processor to automatically inject shopping cart and wishlist badge counts
    globally into all Jinja2 HTML templates.
    """
    g_cart_count = 0
    g_wishlist_count = 0

    if 'user_id' in session:
        user_id = session['user_id']
        
        # 1. Fetch Cart item counts from DB
        cart_res = query_db("SELECT SUM(quantity) as count FROM cart WHERE user_id = ?", (user_id,), one=True)
        if cart_res and cart_res['count'] is not None:
            g_cart_count = cart_res['count']

        # 2. Fetch Wishlist item counts from DB
        wish_res = query_db("SELECT COUNT(*) as count FROM wishlist WHERE user_id = ?", (user_id,), one=True)
        if wish_res and wish_res['count'] is not None:
            g_wishlist_count = wish_res['count']
    else:
        # Fetch cart counts from guest session
        session_cart = session.get('cart', {})
        g_cart_count = sum(session_cart.values())

    return dict(
        g_cart_count=g_cart_count,
        g_wishlist_count=g_wishlist_count
    )

if __name__ == '__main__':
    print("TimeZone Store starting server locally...")
    app.run(debug=True, port=5000)
