# cart.py: Route controller for cart management, checkout, payment simulation, and invoicing.

import random
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Watch, Cart, Order, Payment

cart_bp = Blueprint('cart', __name__)

def calculate_cart_totals(cart_items, coupon_code=None):
    """
    Helper function to calculate subtotals, coupon discounts, GST, and final totals.
    """
    subtotal = sum(item['subtotal'] for item in cart_items)
    
    # Coupon Discount logic (e.g. WELCOME10 gives 10% discount)
    discount_amount = 0.0
    if coupon_code and coupon_code.upper() == 'WELCOME10':
        discount_amount = round(subtotal * 0.10, 2)
    elif subtotal >= 100000.0:  # Automatic premium client discount
        discount_amount = round(subtotal * 0.05, 2)

    taxable_amount = subtotal - discount_amount
    gst_amount = round(taxable_amount * 0.18, 2)  # 18% GST standard in India
    final_amount = round(taxable_amount + gst_amount, 2)

    return {
        'subtotal': round(subtotal, 2),
        'discount_amount': discount_amount,
        'gst_amount': gst_amount,
        'final_amount': final_amount
    }

@cart_bp.route('/cart', methods=['GET', 'POST'])
def view_cart():
    """
    Displays current cart items and calculated pricing summary.
    Handles coupon code applications.
    """
    coupon_code = request.form.get('coupon_code') or session.get('coupon_code')
    
    if request.method == 'POST' and request.form.get('action') == 'apply_coupon':
        if coupon_code and coupon_code.upper() == 'WELCOME10':
            session['coupon_code'] = coupon_code.upper()
            flash("Coupon WELCOME10 applied! 10% discount deducted.", "success")
        else:
            session.pop('coupon_code', None)
            flash("Invalid or expired coupon code.", "danger")
            coupon_code = None

    if request.method == 'POST' and request.form.get('action') == 'remove_coupon':
        session.pop('coupon_code', None)
        flash("Coupon code removed.", "info")
        coupon_code = None

    cart_items = []
    
    if 'user_id' in session:
        # DB backed cart for logged-in users
        cart_items = Cart.get_user_cart(session['user_id'])
    else:
        # Session backed cart for guest shoppers
        session_cart = session.get('cart', {})
        for w_id, qty in session_cart.items():
            watch = Watch.get_by_id(int(w_id))
            if watch:
                item_dict = dict(watch)
                disc_pct = item_dict['discount']
                orig_price = item_dict['price']
                final_unit_price = orig_price * (1 - disc_pct / 100.0)
                item_dict['quantity'] = qty
                item_dict['final_price'] = round(final_unit_price, 2)
                item_dict['subtotal'] = round(final_unit_price * qty, 2)
                cart_items.append(item_dict)

    totals = calculate_cart_totals(cart_items, coupon_code)
    
    return render_template(
        'cart/cart.html',
        cart_items=cart_items,
        totals=totals,
        coupon_code=coupon_code
    )


@cart_bp.route('/cart/add/<int:watch_id>', methods=['POST'])
def add_to_cart(watch_id):
    """
    Adds an item to the shopping cart.
    """
    watch = Watch.get_by_id(watch_id)
    if not watch:
        flash("Watch not found.", "danger")
        return redirect(url_for('store.collection'))

    qty = int(request.form.get('quantity', 1))
    if qty <= 0:
        qty = 1

    # Check stock limits
    if watch['stock_qty'] < qty:
        flash(f"Sorry, only {watch['stock_qty']} units are available.", "warning")
        return redirect(url_for('store.detail', watch_id=watch_id))

    if 'user_id' in session:
        Cart.add(session['user_id'], watch_id, qty)
    else:
        if 'cart' not in session:
            session['cart'] = {}
        
        session_cart = session['cart']
        # Convert keys to strings because JSON sessions store keys as string
        w_key = str(watch_id)
        session_cart[w_key] = session_cart.get(w_key, 0) + qty
        session['cart'] = session_cart

    flash(f"Successfully added {watch['name']} to your cart!", "success")
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/update/<int:watch_id>', methods=['POST'])
def update_cart(watch_id):
    """
    Updates the quantity of an item in the cart.
    """
    qty = int(request.form.get('quantity', 1))
    
    # Check watch stock limit
    watch = Watch.get_by_id(watch_id)
    if watch and qty > watch['stock_qty']:
        flash(f"Cannot update quantity. Only {watch['stock_qty']} units left in stock.", "warning")
        return redirect(url_for('cart.view_cart'))

    if 'user_id' in session:
        Cart.update_quantity(session['user_id'], watch_id, qty)
    else:
        session_cart = session.get('cart', {})
        w_key = str(watch_id)
        if qty <= 0:
            session_cart.pop(w_key, None)
        else:
            session_cart[w_key] = qty
        session['cart'] = session_cart

    flash("Cart quantity updated.", "success")
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/remove/<int:watch_id>', methods=['POST'])
def remove_from_cart(watch_id):
    """
    Removes an item from the shopping cart.
    """
    if 'user_id' in session:
        Cart.remove(session['user_id'], watch_id)
    else:
        session_cart = session.get('cart', {})
        session_cart.pop(str(watch_id), None)
        session['cart'] = session_cart

    flash("Item removed from your cart.", "success")
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """
    Checkout portal summarizing details, cart lines, taxes, and payment gateways.
    Requires user account login.
    """
    if 'user_id' not in session:
        flash("Please log in to proceed to checkout.", "warning")
        return redirect(url_for('auth.login', next=url_for('cart.checkout')))

    user_id = session['user_id']
    cart_items = Cart.get_user_cart(user_id)

    if not cart_items:
        flash("Your cart is empty. Add watches before checkout.", "warning")
        return redirect(url_for('store.collection'))

    # Verify stock availability for all items in cart before checkout
    for item in cart_items:
        if item['stock_qty'] < item['quantity']:
            flash(f"Insufficient stock for {item['name']}. Please adjust quantity in cart.", "danger")
            return redirect(url_for('cart.view_cart'))

    coupon_code = session.get('coupon_code')
    totals = calculate_cart_totals(cart_items, coupon_code)

    if request.method == 'POST':
        # Retrieve billing/shipping details
        customer_name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        shipping_address = request.form.get('address', '').strip()
        payment_method = request.form.get('payment_method', '')

        if not customer_name or not email or not phone or not shipping_address or not payment_method:
            flash("All shipping and payment fields are required.", "danger")
            return render_template('cart/checkout.html', cart_items=cart_items, totals=totals)

        # 1. Place order record in DB
        payment_status = 'Completed' if payment_method != 'COD' else 'Pending'
        order_status = 'Processing'
        
        try:
            order_id = Order.create(
                user_id=user_id,
                customer_name=customer_name,
                email=email,
                phone=phone,
                shipping_address=shipping_address,
                payment_method=payment_method,
                total_amount=totals['subtotal'],
                discount_amount=totals['discount_amount'],
                gst_amount=totals['gst_amount'],
                final_amount=totals['final_amount'],
                payment_status=payment_status,
                order_status=order_status
            )

            # 2. Store order items & Deduct stock quantity
            for item in cart_items:
                Order.add_item(order_id, item['id'], item['quantity'], item['final_price'])
                Watch.update_stock(item['id'], item['quantity'])

            # 3. Process Payment Simulation log
            transaction_id = f"TXN-{random.randint(10000000, 99999999)}"
            pay_status = 'Success' if payment_method != 'COD' else 'Pending'
            Payment.create(order_id, payment_method, transaction_id, pay_status)

            # 4. Clear database cart
            Cart.clear(user_id)
            session.pop('coupon_code', None) # Consume coupon

            # Redirect to Order confirmation
            return redirect(url_for('cart.confirmation', order_id=order_id))
        except Exception as e:
            flash("An error occurred while placing your order. Please try again.", "danger")
            return render_template('cart/checkout.html', cart_items=cart_items, totals=totals)

    return render_template('cart/checkout.html', cart_items=cart_items, totals=totals)


@cart_bp.route('/order/confirmation/<int:order_id>')
def confirmation(order_id):
    """
    Renders the order confirmation success page.
    """
    if 'user_id' not in session:
        flash("Login required to view confirmation.", "warning")
        return redirect(url_for('auth.login'))

    order = Order.get_by_id(order_id)
    
    if not order or order['user_id'] != session['user_id']:
        flash("Order not found or access denied.", "danger")
        return redirect(url_for('main.index'))

    items = Order.get_items(order_id)
    payments = Payment.get_by_order(order_id)
    txn_id = payments[0]['transaction_id'] if payments else 'N/A'

    return render_template('cart/confirmation.html', order=order, items=items, txn_id=txn_id)


@cart_bp.route('/order/invoice/<int:order_id>')
def invoice(order_id):
    """
    Generates a clean HTML, print-friendly invoice statement.
    Supports Admin access or the placing customer's access.
    """
    if 'user_id' not in session and 'admin_id' not in session:
        flash("Access Denied. Please login.", "danger")
        return redirect(url_for('auth.login'))

    order = Order.get_by_id(order_id)
    if not order:
        flash("Invoice not found.", "danger")
        return redirect(url_for('main.index'))

    # If it's a customer, ensure they own the order
    if 'user_id' in session and order['user_id'] != session['user_id']:
        flash("Unauthorized to view this invoice.", "danger")
        return redirect(url_for('main.index'))

    items = Order.get_items(order_id)
    payments = Payment.get_by_order(order_id)
    txn_id = payments[0]['transaction_id'] if payments else 'N/A'

    return render_template('customer/invoice.html', order=order, items=items, txn_id=txn_id)
