# watch.py: Watch, Brand, and Category models with dynamic filtering and admin control.

from models.db_utils import query_db, insert_db, execute_db

class Watch:
    @staticmethod
    def get_by_id(watch_id):
        """
        Retrieves a single watch with its brand name and category name.
        """
        query = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE w.id = ?
        """
        return query_db(query, (watch_id,), one=True)

    @staticmethod
    def get_all(search=None, category_id=None, brand_id=None, sort_by=None, limit=None):
        """
        Retrieves watches based on search term, category filter, brand filter, and sorting options.
        """
        sql = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE 1=1
        """
        params = []

        if search:
            sql += " AND (w.name LIKE ? OR b.name LIKE ? OR c.name LIKE ? OR w.description LIKE ?)"
            search_pattern = f"%{search}%"
            params.extend([search_pattern, search_pattern, search_pattern, search_pattern])

        if category_id:
            sql += " AND w.category_id = ?"
            params.append(category_id)

        if brand_id:
            sql += " AND w.brand_id = ?"
            params.append(brand_id)

        # Sorting logic
        if sort_by == 'price_asc':
            sql += " ORDER BY (w.price * (1 - w.discount/100.0)) ASC"
        elif sort_by == 'price_desc':
            sql += " ORDER BY (w.price * (1 - w.discount/100.0)) DESC"
        elif sort_by == 'rating_desc':
            sql += " ORDER BY w.rating DESC"
        elif sort_by == 'newest':
            sql += " ORDER BY w.created_at DESC"
        else:
            sql += " ORDER BY w.id ASC"

        if limit:
            sql += " LIMIT ?"
            params.append(limit)

        return query_db(sql, params)

    @staticmethod
    def get_featured(limit=8):
        """
        Retrieves watches marked as featured.
        """
        query = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE w.is_featured = 1
            LIMIT ?
        """
        return query_db(query, (limit,))

    @staticmethod
    def get_new_arrivals(limit=8):
        """
        Retrieves watches marked as new arrivals.
        """
        query = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE w.is_new_arrival = 1
            ORDER BY w.created_at DESC
            LIMIT ?
        """
        return query_db(query, (limit,))

    @staticmethod
    def get_best_sellers(limit=8):
        """
        Retrieves watches marked as best sellers.
        """
        query = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE w.is_best_seller = 1
            LIMIT ?
        """
        return query_db(query, (limit,))

    @staticmethod
    def get_related_products(watch_id, category_id, limit=4):
        """
        Retrieves related watches in the same category, excluding the current watch.
        """
        query = """
            SELECT w.*, b.name as brand_name, c.name as category_name
            FROM watches w
            JOIN brands b ON w.brand_id = b.id
            JOIN categories c ON w.category_id = c.id
            WHERE w.category_id = ? AND w.id != ?
            LIMIT ?
        """
        return query_db(query, (category_id, watch_id, limit))

    @staticmethod
    def create(name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url, is_featured, is_new_arrival, is_best_seller):
        """
        Adds a new watch to the database. Used by admin.
        """
        query = """
            INSERT INTO watches (
                name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url, is_featured, is_new_arrival, is_best_seller
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return insert_db(query, (
            name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url, is_featured, is_new_arrival, is_best_seller
        ))

    @staticmethod
    def update(watch_id, name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url, is_featured, is_new_arrival, is_best_seller):
        """
        Updates an existing watch. Used by admin.
        """
        query = """
            UPDATE watches
            SET name = ?, brand_id = ?, category_id = ?, price = ?, discount = ?, rating = ?, description = ?, stock_qty = ?, image_url = ?, is_featured = ?, is_new_arrival = ?, is_best_seller = ?
            WHERE id = ?
        """
        return execute_db(query, (
            name, brand_id, category_id, price, discount, rating, description, stock_qty, image_url, is_featured, is_new_arrival, is_best_seller, watch_id
        ))

    @staticmethod
    def delete(watch_id):
        """
        Deletes a watch from the database. Used by admin.
        """
        query = "DELETE FROM watches WHERE id = ?"
        return execute_db(query, (watch_id,))

    @staticmethod
    def update_stock(watch_id, qty_to_deduct):
        """
        Reduces stock quantity for a watch after purchase.
        Ensures stock does not drop below zero.
        """
        query = """
            UPDATE watches
            SET stock_qty = MAX(0, stock_qty - ?)
            WHERE id = ?
        """
        return execute_db(query, (qty_to_deduct, watch_id))


class Category:
    @staticmethod
    def get_all():
        """
        Retrieves all categories.
        """
        query = "SELECT * FROM categories ORDER BY name ASC"
        return query_db(query)

    @staticmethod
    def get_by_id(category_id):
        """
        Retrieves a single category by ID.
        """
        query = "SELECT * FROM categories WHERE id = ?"
        return query_db(query, (category_id,), one=True)

    @staticmethod
    def create(name, description):
        """
        Creates a new category.
        """
        query = "INSERT INTO categories (name, description) VALUES (?, ?)"
        return insert_db(query, (name, description))

    @staticmethod
    def update(category_id, name, description):
        """
        Updates a category's name and description.
        """
        query = "UPDATE categories SET name = ?, description = ? WHERE id = ?"
        return execute_db(query, (name, description, category_id))

    @staticmethod
    def delete(category_id):
        """
        Deletes a category.
        """
        query = "DELETE FROM categories WHERE id = ?"
        return execute_db(query, (category_id,))


class Brand:
    @staticmethod
    def get_all():
        """
        Retrieves all brands.
        """
        query = "SELECT * FROM brands ORDER BY name ASC"
        return query_db(query)

    @staticmethod
    def get_by_id(brand_id):
        """
        Retrieves a brand by ID.
        """
        query = "SELECT * FROM brands WHERE id = ?"
        return query_db(query, (brand_id,), one=True)

    @staticmethod
    def create(name, description):
        """
        Creates a new brand.
        """
        query = "INSERT INTO brands (name, description) VALUES (?, ?)"
        return insert_db(query, (name, description))

    @staticmethod
    def update(brand_id, name, description):
        """
        Updates a brand's name and description.
        """
        query = "UPDATE brands SET name = ?, description = ? WHERE id = ?"
        return execute_db(query, (name, description, brand_id))

    @staticmethod
    def delete(brand_id):
        """
        Deletes a brand.
        """
        query = "DELETE FROM brands WHERE id = ?"
        return execute_db(query, (brand_id,))
