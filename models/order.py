# order.py: Order, OrderItem, and Payment models for checkout and invoicing.

from models.db_utils import query_db, insert_db, execute_db

class Order:
    @staticmethod
    def create(user_id, customer_name, email, phone, shipping_address, payment_method, total_amount, discount_amount, gst_amount, final_amount, payment_status='Pending', order_status='Processing'):
        """
        Creates a new order record. Returns the order ID.
        """
        query = """
            INSERT INTO orders (
                user_id, customer_name, email, phone, shipping_address, payment_method, payment_status, order_status, total_amount, discount_amount, gst_amount, final_amount
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return insert_db(query, (
            user_id, customer_name, email, phone, shipping_address, payment_method, payment_status, order_status, total_amount, discount_amount, gst_amount, final_amount
        ))

    @staticmethod
    def get_by_id(order_id):
        """
        Retrieves an order by its ID.
        """
        query = "SELECT * FROM orders WHERE id = ?"
        return query_db(query, (order_id,), one=True)

    @staticmethod
    def get_by_user(user_id):
        """
        Retrieves all orders placed by a specific user.
        """
        query = "SELECT * FROM orders WHERE user_id = ? ORDER BY order_date DESC"
        return query_db(query, (user_id,))

    @staticmethod
    def get_all():
        """
        Retrieves all orders. Used by admin panel.
        """
        query = "SELECT * FROM orders ORDER BY order_date DESC"
        return query_db(query)

    @staticmethod
    def update_status(order_id, order_status, payment_status=None):
        """
        Updates the statuses of an order.
        """
        if payment_status:
            query = """
                UPDATE orders
                SET order_status = ?, payment_status = ?
                WHERE id = ?
            """
            return execute_db(query, (order_status, payment_status, order_id))
        else:
            query = """
                UPDATE orders
                SET order_status = ?
                WHERE id = ?
            """
            return execute_db(query, (order_status, order_id))

    @staticmethod
    def add_item(order_id, watch_id, quantity, price_per_unit):
        """
        Inserts a product item line for an order.
        """
        query = """
            INSERT INTO order_items (order_id, watch_id, quantity, price_per_unit)
            VALUES (?, ?, ?, ?)
        """
        return insert_db(query, (order_id, watch_id, quantity, price_per_unit))

    @staticmethod
    def get_items(order_id):
        """
        Retrieves all items belonging to a specific order, including watch details.
        """
        query = """
            SELECT oi.*, w.name as watch_name, w.image_url, b.name as brand_name
            FROM order_items oi
            LEFT JOIN watches w ON oi.watch_id = w.id
            LEFT JOIN brands b ON w.brand_id = b.id
            WHERE oi.order_id = ?
        """
        return query_db(query, (order_id,))


class Payment:
    @staticmethod
    def create(order_id, payment_method, transaction_id, payment_status):
        """
        Logs a simulated payment transaction.
        """
        query = """
            INSERT INTO payments (order_id, payment_method, transaction_id, payment_status)
            VALUES (?, ?, ?, ?)
        """
        return insert_db(query, (order_id, payment_method, transaction_id, payment_status))

    @staticmethod
    def get_by_order(order_id):
        """
        Retrieves payment logs for a given order.
        """
        query = "SELECT * FROM payments WHERE order_id = ? ORDER BY payment_date DESC"
        return query_db(query, (order_id,))
