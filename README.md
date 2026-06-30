# TimeZone - Premium Watch Store E-Commerce Web App

**TimeZone** is a complete, professional, and visually stunning E-Commerce Watch Shopping Web Application built with **Python (Flask)**, **SQLite**, **HTML5**, **CSS3 (Vanilla + Animations)**, **Bootstrap 5**, and **JavaScript**.

This project represents a professional-grade web application architecture suitable for B.Tech final year / summer training project presentations. It features a complete Model-View-Controller (MVC) structure, secure session management, database transaction controls, inventory stock deduction triggers, and simulated multi-gateway checkout systems.

---

## 🌟 Core Features

### 1. Customer Experience
- **Interactive Landing Page:** Luxury dark-gold layout, sliding cards, and custom category blocks.
- **Dynamic Search & Curation:** Search watches, filter products by category or brand, and sort dynamically by price/ratings.
- **Product Details View:** Interactive zoomable image wrapper, stock level alarms, recently viewed trackers, and simulated customer reviews.
- **Shopping Cart & Checkout:** AJAX-style qty modifiers, tax calculation (18% GST), promotional discounts (e.g. `WELCOME10` code), and UPI/Card billing forms.
- **Wishlist & History:** Client dashboard displaying personalized wishlists, profiles, and chronological purchase histories.
- **Receipt Invoicing:** Print-friendly transaction invoice layout sheets with automated billing breakdowns.

### 2. Admin Capabilities
- **Command Dashboard:** Live sales revenue totals, shopper registration stats, stock levels, and transaction count tallies.
- **Product Curation (CRUD):** Add, update, or delete watch products with customizable details, tags, ratings, and image links.
- **Categories & Brands Managers:** Add/delete category definitions and brand collections dynamically.
- **Customer Logs:** Access customer databases and shipping records.
- **Order Management:** Modify shipment stages (Processing, Shipped, Delivered, Cancelled) and payment logs.

---

## ⚙️ Technologies Used

- **Backend:** Python 3, Flask framework.
- **Session Caching:** Flask-Session (caching active client shopping carts).
- **Database:** SQLite3.
- **Security:** Werkzeug password security (hashing user and admin accounts).
- **Frontend UI:** Bootstrap 5, FontAwesome 6 icons, Animate.css, Google Fonts (Outfit & Playfair Display).
- **Frontend Logic:** Native JavaScript (ES6) for DOM controls, alerts, and modal operations.

---

## 📂 Project Structure

```text
e-commerce/
│
├── database/
│   ├── schema.sql           # Database tables creation scripts
│   ├── init_db.py           # DB initializer & 50+ watches seeder
│   └── database.db          # SQLite Database file
│
├── models/                  # MVC Model Layer (Database queries)
│   ├── __init__.py
│   ├── db_utils.py          # SQL injection protection wrappers
│   ├── user.py              # User & Admin models + Dashboard metrics
│   ├── watch.py             # Watch, Category & Brand models
│   └── order.py             # Order, OrderItem & Payment models
│   └── wishlist.py          # Cart & Wishlist database models
│
├── routes/                  # MVC Controller Layer (Flask routes)
│   ├── __init__.py
│   ├── auth.py              # Register, login, and logout handlers
│   ├── main.py              # Informational pages & User Profile handlers
│   ├── store.py             # Collection catalog & wishlist handlers
│   └── cart.py              # Cart modifications, checkout & payment handlers
│   └── admin.py             # Management portals & CRUD handlers
│
├── static/                  # Static Assets
│   ├── css/
│   │   └── style.css        # Premium stylesheets and hover animations
│   └── js/
│       └── main.js          # Global scripts, warnings, components
│
├── templates/               # MVC View Layer (Jinja2 Templates)
│   ├── base.html            # Main boilerplate master file
│   ├── index.html           # Landing page
│   ├── auth/                # Login & Registration templates
│   ├── store/               # Collection, details, and wishlist templates
│   ├── cart/                # Shopping cart and checkout templates
│   ├── customer/            # User profile dashboard and invoices
│   └── admin/               # Admin login, analytics, CRUD, and orders
│
├── requirements.txt         # Package dependencies
└── README.md                # Running guides
```

---

## 🚀 Installation & Local Run Guide

Follow these steps to run the application on your local machine:

### 1. Prerequisite
Ensure you have **Python 3.8+** installed. Check using:
```bash
python --version
```

### 2. Set Up Virtual Environment (Recommended)
Navigate to the project workspace and create a virtual environment:
```bash
python -m venv venv
```
Activate the environment:
- **Windows (Command Prompt):**
  ```bash
  venv\Scripts\activate
  ```
- **Windows (PowerShell):**
  ```bash
  .\venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
Run the command below to install all requirements:
```bash
pip install -r requirements.txt
```

### 4. Initialize the Database
Compile the database structure and seed the initial catalog with 50+ watches:
```bash
python database/init_db.py
```

### 5. Launch the Server
Start the local development server:
```bash
python app.py
```

Open your browser and navigate to:
```text
http://127.0.0.1:5000/
```

---

## 🔑 Default Credentials

### Admin Account
- **Username:** `admin`
- **Password:** `admin123`

### Test Customer Account (Create via Sign Up)
- Or register a new account on the **Register** page to simulate the user experience.

---

## 📄 Academic Deliverables

The workspace includes additional documents for academic submissions:
1. **`PROJECT_REPORT.md`**: Academic report outlining the ER Diagram, Database Schema table fields, System flowcharts, and MVC design structures.
2. **`VIVA_QUESTIONS.md`**: Curated list of 25+ Viva questions and answers covering Flask, SQLite, and sessions.
