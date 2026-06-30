# admin.py: Route controller for admin panel authentication, catalog inventory CRUD, and order management.

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Admin, Watch, Category, Brand, Order, User

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    """
    Decorator to restrict access to authenticated administrators only.
    """
    import functools
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash("Administrator login required.", "danger")
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/admin/login', methods=['GET', 'POST'])
def login():
    """
    Admin authentication login page.
    """
    if 'admin_id' in session:
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash("Provide admin username and password.", "danger")
            return render_template('admin/login.html')

        admin = Admin.get_by_username(username)
        if admin and Admin.verify_password(admin, password):
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            flash("Welcome to TimeZone Management System Portal.", "success")
            return redirect(url_for('admin.dashboard'))
        else:
            flash("Invalid administrator credentials.", "danger")
            return render_template('admin/login.html')

    return render_template('admin/login.html')


@admin_bp.route('/admin/logout')
def logout():
    """
    Log out administrator.
    """
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    flash("Administrator logged out successfully.", "success")
    return redirect(url_for('main.index'))


@admin_bp.route('/admin/dashboard')
@admin_required
def dashboard():
    """
    Admin statistics panel displaying sales, user, order, watch, and inventory warnings.
    """
    stats = Admin.get_stats()
    recent_orders = Order.get_all()[:10]  # Get top 10 recent orders
    
    # Enrich recent orders with item count
    enriched_orders = []
    for order in recent_orders:
        order_dict = dict(order)
        order_dict['items_count'] = len(Order.get_items(order['id']))
        enriched_orders.append(order_dict)

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        recent_orders=enriched_orders
    )


@admin_bp.route('/admin/watches', methods=['GET', 'POST'])
@admin_required
def watches():
    """
    Watch inventory table lists and watch insertion handler.
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        brand_id = int(request.form.get('brand_id'))
        category_id = int(request.form.get('category_id'))
        price = float(request.form.get('price', 0))
        discount = float(request.form.get('discount', 0))
        rating = float(request.form.get('rating', 4.5))
        description = request.form.get('description', '').strip()
        stock_qty = int(request.form.get('stock_qty', 0))
        image_url = request.form.get('image_url', '').strip() or 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=600&q=80'
        
        is_featured = 1 if request.form.get('is_featured') else 0
        is_new_arrival = 1 if request.form.get('is_new_arrival') else 0
        is_best_seller = 1 if request.form.get('is_best_seller') else 0

        try:
            Watch.create(
                name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url,
                is_featured, is_new_arrival, is_best_seller
            )
            flash(f"Successfully added watch product '{name}' to collection.", "success")
        except Exception as e:
            flash("Could not create watch. Verify connection details.", "danger")
        return redirect(url_for('admin.watches'))

    all_watches = Watch.get_all()
    categories = Category.get_all()
    brands = Brand.get_all()

    return render_template(
        'admin/watches.html',
        watches=all_watches,
        categories=categories,
        brands=brands
    )


@admin_bp.route('/admin/watches/edit/<int:watch_id>', methods=['GET', 'POST'])
@admin_required
def edit_watch(watch_id):
    """
    Edits a watch's attributes.
    """
    watch = Watch.get_by_id(watch_id)
    if not watch:
        flash("Watch not found.", "danger")
        return redirect(url_for('admin.watches'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        brand_id = int(request.form.get('brand_id'))
        category_id = int(request.form.get('category_id'))
        price = float(request.form.get('price', 0))
        discount = float(request.form.get('discount', 0))
        rating = float(request.form.get('rating', 4.5))
        description = request.form.get('description', '').strip()
        stock_qty = int(request.form.get('stock_qty', 0))
        image_url = request.form.get('image_url', '').strip()
        
        is_featured = 1 if request.form.get('is_featured') else 0
        is_new_arrival = 1 if request.form.get('is_new_arrival') else 0
        is_best_seller = 1 if request.form.get('is_best_seller') else 0

        try:
            Watch.update(
                watch_id, name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url,
                is_featured, is_new_arrival, is_best_seller
            )
            flash("Watch specifications updated successfully.", "success")
            return redirect(url_for('admin.watches'))
        except Exception as e:
            flash("Error updating watch. Try again.", "danger")

    categories = Category.get_all()
    brands = Brand.get_all()
    return render_template('admin/edit_watch.html', watch=watch, categories=categories, brands=brands)


@admin_bp.route('/admin/watches/delete/<int:watch_id>', methods=['POST'])
@admin_required
def delete_watch(watch_id):
    """
    Deletes a watch from the inventory.
    """
    try:
        Watch.delete(watch_id)
        flash("Watch successfully deleted from database.", "success")
    except Exception as e:
        flash("Error deleting watch from catalog.", "danger")
    return redirect(url_for('admin.watches'))


@admin_bp.route('/admin/orders', methods=['GET', 'POST'])
@admin_required
def orders():
    """
    Display all customer orders and handle order status updates.
    """
    all_orders = Order.get_all()
    
    # Enrich all orders with details
    orders_list = []
    for order in all_orders:
        o_dict = dict(order)
        o_dict['items'] = Order.get_items(order['id'])
        orders_list.append(o_dict)

    return render_template('admin/orders.html', orders=orders_list)


@admin_bp.route('/admin/orders/update/<int:order_id>', methods=['POST'])
@admin_required
def update_order_status(order_id):
    """
    Modifies order delivery and payment logs.
    """
    order_status = request.form.get('order_status')
    payment_status = request.form.get('payment_status')

    try:
        Order.update_status(order_id, order_status, payment_status)
        flash(f"Order #TZ-{order_id} updated successfully.", "success")
    except Exception as e:
        flash("Error updating order statuses.", "danger")
        
    return redirect(url_for('admin.orders'))


@admin_bp.route('/admin/categories', methods=['GET', 'POST'])
@admin_required
def categories():
    """
    Category listing and creation handler.
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if name:
            try:
                Category.create(name, description)
                flash(f"Created category '{name}'.", "success")
            except Exception:
                flash("Category name already exists.", "danger")
        return redirect(url_for('admin.categories'))

    all_cats = Category.get_all()
    return render_template('admin/categories.html', categories=all_cats)


@admin_bp.route('/admin/categories/delete/<int:cat_id>', methods=['POST'])
@admin_required
def delete_category(cat_id):
    """
    Deletes a category.
    """
    Category.delete(cat_id)
    flash("Category deleted.", "success")
    return redirect(url_for('admin.categories'))


@admin_bp.route('/admin/brands', methods=['GET', 'POST'])
@admin_required
def brands():
    """
    Brand listings and creation handler.
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if name:
            try:
                Brand.create(name, description)
                flash(f"Created brand '{name}'.", "success")
            except Exception:
                flash("Brand name already exists.", "danger")
        return redirect(url_for('admin.brands'))

    all_brands = Brand.get_all()
    return render_template('admin/brands.html', brands=all_brands)


@admin_bp.route('/admin/brands/delete/<int:brand_id>', methods=['POST'])
@admin_required
def delete_brand(brand_id):
    """
    Deletes a brand.
    """
    Brand.delete(brand_id)
    flash("Brand deleted.", "success")
    return redirect(url_for('admin.brands'))


@admin_bp.route('/admin/users')
@admin_required
def users():
    """
    Lists all registered users.
    """
    all_users = User.get_all()
    return render_template('admin/users.html', users=all_users)
