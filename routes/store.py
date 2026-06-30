# store.py: Route controller for watch catalog, details page, and wishlist.

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from models import Watch, Category, Brand, Wishlist

store_bp = Blueprint('store', __name__)

@store_bp.route('/store')
def collection():
    """
    Renders the watch catalog with filters, search, and sorting.
    """
    search = request.args.get('search', '').strip()
    category_id = request.args.get('category')
    brand_id = request.args.get('brand')
    sort_by = request.args.get('sort')

    # Convert filter IDs to integers if provided
    try:
        category_id = int(category_id) if category_id else None
    except ValueError:
        category_id = None

    try:
        brand_id = int(brand_id) if brand_id else None
    except ValueError:
        brand_id = None

    # Fetch filters data for the sidebar
    categories = Category.get_all()
    brands = Brand.get_all()

    # Fetch filtered watch list
    watches = Watch.get_all(
        search=search,
        category_id=category_id,
        brand_id=brand_id,
        sort_by=sort_by
    )

    return render_template(
        'store/collection.html',
        watches=watches,
        categories=categories,
        brands=brands,
        selected_category=category_id,
        selected_brand=brand_id,
        selected_sort=sort_by,
        search_query=search
    )


@store_bp.route('/store/watch/<int:watch_id>')
def detail(watch_id):
    """
    Renders product detail page, logs to 'Recently Viewed', and fetches related watches.
    """
    watch = Watch.get_by_id(watch_id)
    if not watch:
        flash("Watch not found.", "danger")
        return redirect(url_for('store.collection'))

    # Manage 'Recently Viewed Products' in session
    if 'recently_viewed' not in session:
        session['recently_viewed'] = []
    
    # Copy session list to modify
    rv_list = list(session['recently_viewed'])
    if watch_id in rv_list:
        rv_list.remove(watch_id) # Remove duplicates to bump to top
    rv_list.insert(0, watch_id)
    session['recently_viewed'] = rv_list[:4] # Store top 4 items

    # Fetch recently viewed watches details
    recently_viewed_watches = []
    for r_id in session['recently_viewed']:
        if r_id != watch_id: # Exclude current watch from recently viewed list on this page
            w_item = Watch.get_by_id(r_id)
            if w_item:
                recently_viewed_watches.append(w_item)

    # Fetch related products
    related = Watch.get_related_products(watch_id, watch['category_id'], limit=4)

    # Check if user has this watch in wishlist
    in_wishlist = False
    if 'user_id' in session:
        in_wishlist = Wishlist.is_in_wishlist(session['user_id'], watch_id)

    return render_template(
        'store/detail.html',
        watch=watch,
        related_watches=related,
        recently_viewed=recently_viewed_watches,
        in_wishlist=in_wishlist
    )


@store_bp.route('/wishlist')
def wishlist():
    """
    View user's wishlist.
    """
    if 'user_id' not in session:
        flash("Please log in to view your wishlist.", "warning")
        return redirect(url_for('auth.login', next=request.url))

    user_id = session['user_id']
    items = Wishlist.get_user_wishlist(user_id)
    
    return render_template('store/wishlist.html', items=items)


@store_bp.route('/wishlist/toggle/<int:watch_id>', methods=['POST'])
def toggle_wishlist(watch_id):
    """
    Toggle a watch in the user's wishlist (Add if not present, remove if present).
    """
    if 'user_id' not in session:
        flash("Please log in to manage your wishlist.", "warning")
        return redirect(url_for('auth.login', next=request.referrer or url_for('store.collection')))

    user_id = session['user_id']
    
    if Wishlist.is_in_wishlist(user_id, watch_id):
        Wishlist.remove(user_id, watch_id)
        flash("Removed from wishlist.", "success")
    else:
        Wishlist.add(user_id, watch_id)
        flash("Added to wishlist successfully!", "success")
        
    return redirect(request.referrer or url_for('store.collection'))
