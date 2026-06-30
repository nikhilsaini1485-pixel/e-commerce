# TimeZone Watch Store - Viva Questions & Answers

This guide contains a curated list of **25 Viva Questions and Answers** frequently asked by external examiners during B.Tech final year project presentations.

---

### Q1: What is Flask, and why did you choose it over Django for this project?
**Answer:** Flask is a WSGI micro-framework written in Python. It is lightweight, modular, and does not enforce a specific database wrapper or folder structure. We chose Flask for this project because it is highly customizable, beginner-friendly, and offers fine-grained control over database connections and routing configurations, which is ideal for educational training.

### Q2: Explain the MVC (Model-View-Controller) architecture of your application.
**Answer:** Although Flask does not enforce MVC, we structured this project to follow it:
- **Model:** Python classes under `models/` (e.g. `User`, `Watch`, `Order`) that connect to the SQLite database and handle SQL queries.
- **View:** HTML pages inside the `templates/` directory styled with CSS and rendered using the Jinja2 engine.
- **Controller:** Blueprints in `routes/` (e.g., `auth.py`, `cart.py`, `admin.py`) that process HTTP requests, execute business logic, and return appropriate views.

### Q3: What is a Blueprint in Flask, and why is it useful?
**Answer:** A Blueprint is a way to organize a group of related views and routes in Flask. It enables modularity by letting us write controllers in separate files (like splitting Auth, Cart, and Admin routes) and register them in the main `app.py` script. This prevents `app.py` from becoming bloated.

### Q4: How is session management implemented in your web application?
**Answer:** Flask sessions store encrypted data inside client-side cookies using the application's `secret_key`. We use sessions to track logged-in users (storing `user_id` and `user_name`) and cache items in the cart for guest shoppers before they log in.

### Q5: What database did you use, and why?
**Answer:** We used **SQLite3**. It is a serverless, self-contained, configuration-free, transactional SQL database engine. Since the entire database is stored in a single local file (`database.db`), it is highly portable, makes project deployment simple, and does not require running a separate database server.

### Q6: How does the application prevent SQL Injection attacks?
**Answer:** We avoid raw string concatenation (e.g. `f"SELECT * FROM users WHERE email='{email}'"`). Instead, we use **parameterized queries** with placeholder symbols (`?`) in our database utility wrappers. The SQLite driver treats these parameters as literal values rather than executable code, neutralizing SQL Injection vectors.

### Q7: How are user passwords secured in this project?
**Answer:** Passwords are never stored in plain text. We use the `generate_password_hash` function from `werkzeug.security` to hash passwords using PBKDF2 with SHA-256 before saving them to the database. During login, we verify the password using `check_password_hash`.

### Q8: Explain the purpose of `app.context_processor` in your `app.py`.
**Answer:** A context processor in Flask is a function that returns a dictionary. The keys of this dictionary are made globally available as variables in all Jinja2 HTML templates. We use it to inject the current `g_cart_count` and `g_wishlist_count` badges so they display accurately in the navbar on every page.

### Q9: How do you handle guest carts and merge them when a user logs in?
**Answer:** 
1. When a guest adds items to their cart, we store the watch IDs and quantities in the Flask `session['cart']`.
2. When the user logs in, we retrieve this session dictionary and call `Cart.merge_session_cart()`, which saves these items to the SQLite `cart` table.
3. Finally, we clear the session-based cart.

### Q10: How do you handle database connections and ensure they don't leak?
**Answer:** In `models/db_utils.py`, every database operation opens a connection, executes the query, commits the changes if needed, and closes the connection within a `finally` block. This ensures connections are closed even if an exception occurs during query execution.

### Q11: Explain how you implemented the "Low Stock Alert" feature.
**Answer:** In the `watches` table, each watch has a `stock_qty` column. In the product detail template, we check if `watch.stock_qty <= 5`. If it is, we show a warning badge using Bootstrap. In the admin dashboard, we query `SELECT * FROM watches WHERE stock_qty <= 5` and display these items in an action board.

### Q12: How are order inventory quantities adjusted after checkout?
**Answer:** When an order is placed, we start a transaction. For each item in the order, we execute an UPDATE statement: `UPDATE watches SET stock_qty = MAX(0, stock_qty - ?) WHERE id = ?`. This reduces the inventory stock by the purchased quantity.

### Q13: What is the purpose of `sqlite3.Row` row factory?
**Answer:** By default, sqlite3 queries return tuples (e.g., `('Rolex', 850000)`). Setting `conn.row_factory = sqlite3.Row` configures the database connection to return dictionary-like row objects. This allows us to access column values by name (e.g., `row['name']`), improving code readability.

### Q14: Explain the difference between primary keys and foreign keys in your schema.
**Answer:** 
- A **Primary Key** (e.g., `id` in `users`) uniquely identifies each row in a table.
- A **Foreign Key** (e.g., `brand_id` in `watches` referencing `id` in `brands`) establishes a link between tables, enforcing referential integrity.

### Q15: How did you implement the coupon code system?
**Answer:** We created a helper function `calculate_cart_totals`. It checks if a coupon code (like `WELCOME10`) is stored in the session. If it matches, it deducts a 10% discount from the items subtotal before calculating the 18% GST and final payable amount.

### Q16: How do you protect administrative routes from unauthorized access?
**Answer:** We created a Python decorator named `@admin_required` in `routes/admin.py`. This decorator checks if `admin_id` exists in the Flask session. If it is missing, it blocks access, flashes an error message, and redirects the user to the admin login page.

### Q17: What templating engine does Flask use, and what are its key features?
**Answer:** Flask uses **Jinja2**. Key features include:
- **Template Inheritance:** Using `{% extends 'base.html' %}` and `{% block content %}` to reuse page headers, navbars, and footers.
- **Filters:** Modifiers like `| int` or `| upper` to format output.
- **Control Structures:** `{% if %}` and `{% for %}` loops to render dynamic database content.

### Q18: What is the significance of the `requirements.txt` file?
**Answer:** It lists all the external Python libraries and their specific versions required to run the project. Running `pip install -r requirements.txt` automates the installation of these dependencies, ensuring the project runs identically across different developer systems.

### Q19: How are payments simulated in this application?
**Answer:** Since this is a training project, we simulate payments instead of integrating a live gateway.
1. The user selects a mock payment method (UPI, Debit/Credit Card, or Cash on Delivery).
2. We collect simulated details (like card number or UPI ID) and validate them using JavaScript.
3. Upon form submission, we generate a mock transaction ID (e.g., `TXN-87429104`), log it to the `payments` table with a status of 'Success' (or 'Pending' for COD), and complete the checkout process.

### Q20: What are the main tables in your database schema?
**Answer:** The database schema consists of 10 tables:
1. `users` (customer records)
2. `admin` (administrator records)
3. `categories` (product divisions)
4. `brands` (watch manufacturers)
5. `watches` (product details and stock)
6. `cart` (active database-backed shopping cart)
7. `wishlist` (bookmarked items)
8. `orders` (general order records)
9. `order_items` (items included in each order)
10. `payments` (transaction log history)

### Q21: How is the printable invoice sheet styled?
**Answer:** The invoice template `templates/customer/invoice.html` uses high-contrast typography (dark text on a clean white background) to ensure it is printer-friendly. We use CSS media queries (`@media print`) to automatically hide navigation links, buttons, and footers when the page is printed or saved as a PDF.

### Q22: What is referential integrity, and how do you enforce it in SQLite?
**Answer:** Referential integrity ensures that relationships between tables remain consistent. For example, you cannot add a watch with a `brand_id` that does not exist in the `brands` table. In SQLite, we enforce this by running `PRAGMA foreign_keys = ON;` on every database connection.

### Q23: Explain the `ON DELETE CASCADE` constraint used in your schema.
**Answer:** It is a referential action. For example, if a category is deleted from the `categories` table, `ON DELETE CASCADE` automatically deletes all watches associated with that category from the `watches` table. This prevents orphan rows in the database.

### Q24: How did you implement the "Recently Viewed Products" feature?
**Answer:** We maintain a list of watch IDs in `session['recently_viewed']`. When a user visits a watch's detail page, we add that watch's ID to the front of the list, remove any duplicate entries, and truncate the list to a maximum of 4 items. We then query and display these watches on the details page.

### Q25: How would you scale this application to support millions of users in production?
**Answer:** 
1. **Database:** Replace SQLite with a robust relational database like PostgreSQL or MySQL.
2. **Caching:** Integrate Redis to cache database queries and handle session storage.
3. **Storage:** Store watch images on a Cloud Object Storage service (like Google Cloud Storage or AWS S3) rather than the local filesystem.
4. **Deploying:** Deploy the application using a WSGI server like Gunicorn behind an Nginx reverse proxy, and scale it across multiple instances using Docker and Kubernetes.
