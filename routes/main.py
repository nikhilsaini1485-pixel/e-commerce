# main.py: Main routes for landing, informational pages, and user dashboards.

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Watch, User, Order

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """
    Render home page with featured, new arrival, and best seller watches.
    """
    featured = Watch.get_featured(limit=8)
    new_arrivals = Watch.get_new_arrivals(limit=8)
    best_sellers = Watch.get_best_sellers(limit=8)
    
    return render_template(
        'index.html',
        featured_watches=featured,
        new_arrivals=new_arrivals,
        best_sellers=best_sellers
    )

@main_bp.route('/about')
def about():
    """
    Render about page.
    """
    return render_template('pages/about.html')

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """
    Render contact page.
    """
    return render_template('pages/contact.html')

@main_bp.route('/faq')
def faq():
    """
    Render FAQ page.
    """
    return render_template('pages/faq.html')

@main_bp.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    """
    Render logged-in user dashboard.
    Allows user to update profile details and inspect order history.
    """
    if 'user_id' not in session:
        flash("Please log in to view your dashboard.", "warning")
        return redirect(url_for('auth.login', next=request.url))

    user_id = session['user_id']
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        if not name:
            flash("Name cannot be empty.", "danger")
        else:
            try:
                User.update_profile(user_id, name, phone, address)
                session['user_name'] = name # Update session cache
                flash("Profile updated successfully!", "success")
            except Exception as e:
                flash("Could not update profile. Try again.", "danger")

    user_info = User.get_by_id(user_id)
    user_orders = Order.get_by_user(user_id)
    
    # Enrich orders with item lists
    enriched_orders = []
    for order in user_orders:
        order_dict = dict(order)
        order_dict['items'] = Order.get_items(order['id'])
        enriched_orders.append(order_dict)

    return render_template('customer/dashboard.html', user=user_info, orders=enriched_orders)
