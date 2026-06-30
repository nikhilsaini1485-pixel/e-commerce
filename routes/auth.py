# auth.py: Authentication routes for registration, login, and session management.
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
#from flask import Blueprint, render_url_template, render_template, request, redirect, url_for, flash, session
from models import User, Cart

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Handle user registration.
    """
    if 'user_id' in session:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        # Validation
        if not name or not email or not password:
            flash("Name, email, and password are required.", "danger")
            return render_template('auth/register.html')

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('auth/register.html')

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template('auth/register.html')

        # Check if email exists
        existing_user = User.get_by_email(email)
        if existing_user:
            flash("Email address is already registered.", "danger")
            return render_template('auth/register.html')

        # Create user
        try:
            User.create(name, email, password, phone, address)
            flash("Registration successful! Please login below.", "success")
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash("An error occurred during registration. Please try again.", "danger")
            return render_template('auth/register.html')

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handle user login.
    """
    if 'user_id' in session:
        return redirect(url_for('main.index'))

    # Store referral page for redirect after login
    next_page = request.args.get('next')

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template('auth/login.html')

        user = User.get_by_email(email)
        if user and User.verify_password(user, password):
            # Establish session
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']

            # Merge guest session cart into database cart
            session_cart = session.get('cart', {})
            if session_cart:
                Cart.merge_session_cart(user['id'], session_cart)
                # Clear session cart once merged
                session.pop('cart', None)

            flash(f"Welcome back, {user['name']}!", "success")
            
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.index'))
        else:
            flash("Invalid email or password.", "danger")
            return render_template('auth/login.html')

    return render_template('auth/login.html', next_page=next_page)


@auth_bp.route('/logout')
def logout():
    """
    Log user out by clearing sessions.
    """
    session.pop('user_id', None)
    session.pop('user_name', None)
    session.pop('user_email', None)
    flash("You have been logged out successfully.", "success")
    return redirect(url_for('main.index'))
