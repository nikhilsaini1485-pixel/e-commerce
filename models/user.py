# user.py: User and Admin models for authentication, profile management, and admin stats.

from werkzeug.security import generate_password_hash, check_password_hash
from models.db_utils import query_db, insert_db, execute_db

class User:
    @staticmethod
    def create(name, email, password, phone=None, address=None):
        """
        Creates a new user with a hashed password.
        """
        password_hash = generate_password_hash(password)
        query = """
            INSERT INTO users (name, email, password_hash, phone, address)
            VALUES (?, ?, ?, ?, ?)
        """
        return insert_db(query, (name, email, password_hash, phone, address))

    @staticmethod
    def get_by_id(user_id):
        """
        Retrieves a user by their ID.
        """
        query = "SELECT * FROM users WHERE id = ?"
        return query_db(query, (user_id,), one=True)

    @staticmethod
    def get_by_email(email):
        """
        Retrieves a user by their email address.
        """
        query = "SELECT * FROM users WHERE email = ?"
        return query_db(query, (email,), one=True)

    @staticmethod
    def verify_password(user, password):
        """
        Verifies if a password matches the user's password hash.
        """
        if not user or not user['password_hash']:
            return False
        return check_password_hash(user['password_hash'], password)

    @staticmethod
    def update_profile(user_id, name, phone, address):
        """
        Updates the user's profile information.
        """
        query = """
            UPDATE users
            SET name = ?, phone = ?, address = ?
            WHERE id = ?
        """
        return execute_db(query, (name, phone, address, user_id))

    @staticmethod
    def get_all():
        """
        Retrieves all users. Useful for admin panel.
        """
        query = "SELECT id, name, email, phone, address, created_at FROM users ORDER BY created_at DESC"
        return query_db(query)


class Admin:
    @staticmethod
    def get_by_id(admin_id):
        """
        Retrieves admin by ID.
        """
        query = "SELECT * FROM admin WHERE id = ?"
        return query_db(query, (admin_id,), one=True)

    @staticmethod
    def get_by_username(username):
        """
        Retrieves admin by username.
        """
        query = "SELECT * FROM admin WHERE username = ?"
        return query_db(query, (username,), one=True)

    @staticmethod
    def verify_password(admin, password):
        """
        Verifies if password matches the admin's hash.
        """
        if not admin or not admin['password_hash']:
            return False
        return check_password_hash(admin['password_hash'], password)

    @staticmethod
    def get_stats():
        """
        Returns key metrics for the admin dashboard:
        - Total Sales
        - Total Users
        - Total Orders
        - Total Products
        - Low stock products (count and list)
        """
        stats = {}
        
        # Total Sales (Completed payments or orders that are Paid/Delivered)
        sales_query = "SELECT SUM(final_amount) as total FROM orders WHERE payment_status = 'Completed' OR order_status = 'Delivered'"
        sales_res = query_db(sales_query, one=True)
        stats['total_sales'] = sales_res['total'] if sales_res and sales_res['total'] is not None else 0.0

        # Total Users
        users_query = "SELECT COUNT(*) as count FROM users"
        users_res = query_db(users_query, one=True)
        stats['total_users'] = users_res['count'] if users_res else 0

        # Total Orders
        orders_query = "SELECT COUNT(*) as count FROM orders"
        orders_res = query_db(orders_query, one=True)
        stats['total_orders'] = orders_res['count'] if orders_res else 0

        # Total Watches
        watches_query = "SELECT COUNT(*) as count FROM watches"
        watches_res = query_db(watches_query, one=True)
        stats['total_watches'] = watches_res['count'] if watches_res else 0

        # Low Stock (Stock <= 5)
        low_stock_query = """
            SELECT w.*, b.name as brand_name, c.name as category_name 
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE w.stock_qty <= 5
        """
        low_stock = query_db(low_stock_query)
        stats['low_stock_count'] = len(low_stock)
        stats['low_stock_items'] = low_stock

        return stats
