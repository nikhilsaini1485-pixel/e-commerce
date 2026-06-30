# wishlist.py: Wishlist and Cart models for database-backed shopping features.

from models.db_utils import query_db, insert_db, execute_db

class Wishlist:
    @staticmethod
    def add(user_id, watch_id):
        """
        Adds a watch to the user's wishlist.
        Safeguarded with UNIQUE constraint in database.
        """
        query = "INSERT OR IGNORE INTO wishlist (user_id, watch_id) VALUES (?, ?)"
        return insert_db(query, (user_id, watch_id))

    @staticmethod
    def remove(user_id, watch_id):
        """
        Removes a watch from the user's wishlist.
        """
        query = "DELETE FROM wishlist WHERE user_id = ? AND watch_id = ?"
        return execute_db(query, (user_id, watch_id))

    @staticmethod
    def get_user_wishlist(user_id):
        """
        Retrieves all watches in a user's wishlist, including details.
        """
        query = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM wishlist wl
            JOIN watches w ON wl.watch_id = w.id
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE wl.user_id = ?
            ORDER BY wl.id DESC
        """
        return query_db(query, (user_id,))

    @staticmethod
    def is_in_wishlist(user_id, watch_id):
        """
        Checks if a watch is in the user's wishlist. Returns boolean.
        """
        query = "SELECT 1 FROM wishlist WHERE user_id = ? AND watch_id = ?"
        res = query_db(query, (user_id, watch_id), one=True)
        return res is not None


class Cart:
    @staticmethod
    def add(user_id, watch_id, quantity=1):
        """
        Adds a watch to the user's database cart.
        If it already exists, increments the quantity.
        """
        # Check if item exists in cart
        exist_query = "SELECT id, quantity FROM cart WHERE user_id = ? AND watch_id = ?"
        item = query_db(exist_query, (user_id, watch_id), one=True)

        if item:
            new_qty = item['quantity'] + quantity
            update_query = "UPDATE cart SET quantity = ? WHERE id = ?"
            return execute_db(update_query, (new_qty, item['id']))
        else:
            insert_query = "INSERT INTO cart (user_id, watch_id, quantity) VALUES (?, ?, ?)"
            return insert_db(insert_query, (user_id, watch_id, quantity))

    @staticmethod
    def remove(user_id, watch_id):
        """
        Removes an item from the user's cart.
        """
        query = "DELETE FROM cart WHERE user_id = ? AND watch_id = ?"
        return execute_db(query, (user_id, watch_id))

    @staticmethod
    def update_quantity(user_id, watch_id, quantity):
        """
        Updates the quantity of a watch in the user's cart.
        If quantity is <= 0, the item is removed.
        """
        if quantity <= 0:
            return Cart.remove(user_id, watch_id)
        
        query = "UPDATE cart SET quantity = ? WHERE user_id = ? AND watch_id = ?"
        return execute_db(query, (quantity, user_id, watch_id))

    @staticmethod
    def get_user_cart(user_id):
        """
        Retrieves all items in a user's database cart, with complete price and watch details.
        Calculates discounted prices.
        """
        query = """
            SELECT ct.quantity, w.*, b.name as brand_name, c.name as category_name
            FROM cart ct
            JOIN watches w ON ct.watch_id = w.id
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE ct.user_id = ?
            ORDER BY ct.id DESC
        """
        cart_items = query_db(query, (user_id,))
        processed_items = []
        
        for item in cart_items:
            # Convert SQLite Row to dict to allow adding custom calculated fields
            item_dict = dict(item)
            # Calculate final unit price after discount
            discount_percent = item_dict['discount']
            original_price = item_dict['price']
            final_unit_price = original_price * (1 - discount_percent / 100.0)
            item_dict['final_price'] = round(final_unit_price, 2)
            item_dict['subtotal'] = round(final_unit_price * item_dict['quantity'], 2)
            processed_items.append(item_dict)
            
        return processed_items

    @staticmethod
    def clear(user_id):
        """
        Clears the user's database cart.
        """
        query = "DELETE FROM cart WHERE user_id = ?"
        return execute_db(query, (user_id,))

    @staticmethod
    def merge_session_cart(user_id, session_cart):
        """
        Merges items stored in the session cart (guest cart) into the database cart upon login.
        session_cart is expected to be a dictionary: {watch_id: quantity}
        """
        if not session_cart:
            return
        
        for watch_id, qty in session_cart.items():
            try:
                watch_id_int = int(watch_id)
                qty_int = int(qty)
                Cart.add(user_id, watch_id_int, qty_int)
            except ValueError:
                continue
