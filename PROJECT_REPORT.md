# Project Report - TimeZone Premium Watch Store

**Project Title:** TimeZone - Premium Watch Store E-Commerce Web Application  
**Scope:** B.Tech Final Year / Summer Training Project  
**Platform:** Python (Flask), SQLite3, Bootstrap 5, Jinja2, JavaScript  

---

## 1. Project Introduction & Objectives

### 1.1 Introduction
The watch retail industry is shifting online, demanding interactive storefronts, secure user logins, responsive catalogs, and transaction security. **TimeZone** is a prototype e-commerce web platform designed to satisfy these modern web design standards.

### 1.2 Objectives
- **Demonstrate MVC Pattern:** Implement a clean separation of Model (SQLite helper classes), View (Jinja2 templates), and Controller (Flask blueprints).
- **Secure Transactions:** Prevent SQL injections through tokenized parameter querying and hash customer passwords.
- **Dynamic Curation:** Offer full filter-and-sort parameters to simulate premium shopping interfaces.
- **Inventory Tracking:** Automate inventory stock deductions upon successful customer purchases.
- **Administrative Control:** Provide administrative CRUD portals to supervise watch listings, categories, and order fulfillment.

---

## 2. System Specifications

### 2.1 Software Prerequisites
- **Operating System:** Windows 10/11, macOS, or Linux.
- **Programming Language:** Python 3.8 or higher.
- **Web Browser:** Google Chrome, Microsoft Edge, Mozilla Firefox, or Apple Safari.
- **IDE:** Visual Studio Code (VS Code) or PyCharm.

### 2.2 Python Dependencies
- **Flask:** Core micro-framework.
- **Flask-Session:** Key-value session storage.
- **Werkzeug:** Cryptographic hashing helper.

---

## 3. Entity-Relationship (ER) Diagram

The relationships between the 10 SQLite database tables are visualized below in this Mermaid diagram:

```mermaid
erDiagram
    USERS ||--o{ CART : "has items"
    USERS ||--o{ WISHLIST : "bookmarks"
    USERS ||--o{ ORDERS : "places"
    
    CATEGORIES ||--o{ WATCHES : "classifies"
    BRANDS ||--o{ WATCHES : "manufactures"
    
    WATCHES ||--o{ CART : "added to"
    WATCHES ||--o{ WISHLIST : "added to"
    WATCHES ||--o{ ORDER_ITEMS : "details"
    
    ORDERS ||--o{ ORDER_ITEMS : "contains"
    ORDERS ||--|| PAYMENTS : "billed by"
```

### 3.1 Table Relations Summary
- **One-to-Many (`1:N`):**
  - A `Category` classifies multiple `Watches`.
  - A `Brand` manufactures multiple `Watches`.
  - A `User` places multiple `Orders`.
  - An `Order` contains multiple line `Order Items`.
- **Many-to-Many (`M:N`):**
  - `Users` add multiple `Watches` to `Cart` / `Wishlist` (represented via joint linking tables).

---

## 4. Database Schema Tables

### 4.1 `users` Table
Stores registered shopper profiles.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique ID of the customer. |
| `name` | TEXT | NOT NULL | Customer name. |
| `email` | TEXT | UNIQUE, NOT NULL | Login email (unique index). |
| `password_hash`| TEXT | NOT NULL | Cryptographically hashed password. |
| `phone` | TEXT | - | Mobile contact number. |
| `address` | TEXT | - | Default home delivery address. |
| `created_at` | TIMESTAMP| DEFAULT CURRENT_TIMESTAMP | Date account was created. |

### 4.2 `admin` Table
Stores administrator credentials.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique admin ID. |
| `username` | TEXT | UNIQUE, NOT NULL | Unique login handle. |
| `password_hash`| TEXT | NOT NULL | Hashed password. |
| `email` | TEXT | UNIQUE | Admin email contact. |
| `created_at` | TIMESTAMP| DEFAULT CURRENT_TIMESTAMP | Account creation timestamp. |

### 4.3 `watches` Table
Holds product catalog specs.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique product ID. |
| `name` | TEXT | NOT NULL | Watch model name. |
| `brand_id` | INTEGER | FOREIGN KEY REFERENCES `brands` | Brand ID link. |
| `category_id` | INTEGER | FOREIGN KEY REFERENCES `categories` | Category ID link. |
| `price` | REAL | NOT NULL | Base cost (INR). |
| `discount` | REAL | DEFAULT 0.0 | Percentage deduction (e.g. 10.0 for 10% off). |
| `rating` | REAL | DEFAULT 4.5 | Score between 1.0 and 5.0. |
| `description` | TEXT | - | Product specs details. |
| `stock_qty` | INTEGER | DEFAULT 0, NOT NULL | Inventory count remaining. |
| `image_url` | TEXT | - | Hosted picture web link. |
| `is_featured` | INTEGER | DEFAULT 0 | 1 for featured spotlight, 0 otherwise. |
| `is_new_arrival`| INTEGER | DEFAULT 0 | 1 for recent drops, 0 otherwise. |
| `is_best_seller`| INTEGER | DEFAULT 0 | 1 for high sales, 0 otherwise. |

---

## 5. System Architecture Flowchart

Below is the user flow diagram from catalog search to checkout and shipping:

```mermaid
flowchart TD
    Start([Launch TimeZone Website]) --> Home{Home Page}
    Home -->|Search / Filter| Catalog[Watch Collection Page]
    Catalog -->|Click Watch| Details[Watch Details View]
    
    Details -->|Add to Cart| Cart[Shopping Cart Page]
    Cart -->|Apply Promo WELCOME10| Cart
    Cart -->|Proceed| LoginCheck{Is User Logged In?}
    
    LoginCheck -->|No| Login[Customer Login Screen]
    Login -->|Register if new| Register[Register Screen]
    Register --> Login
    Login -->|Success| Cart
    
    LoginCheck -->|Yes| Checkout[Checkout Billing Screen]
    Checkout -->|Provide Shipping Address| PaySimulation{Select Payment Method}
    
    PaySimulation -->|UPI / Card| PaymentSim[Secure Gateway Simulator]
    PaySimulation -->|COD| PlaceOrder[Process Order in Database]
    PaymentSim -->|Success| PlaceOrder
    
    PlaceOrder --> DeductStock[Update Watches Table: Deduct Stock]
    DeductStock --> CreatePaymentLog[Insert Payments Table]
    CreatePaymentLog --> ClearCart[Flush Cart Table]
    ClearCart --> Confirmation[Order Confirmation Receipt]
    Confirmation --> Invoice[Print-Friendly Invoice sheet]
```

---

## 6. MVC Architecture Details

### 6.1 Models (Database Queries)
- **`user.py`:** Manages user authentication hashes, profile updates, and admin dashboard metrics computations.
- **`watch.py`:** Handles catalog queries, including search matching, brand/category filters, sorting adjustments, and stock updates.
- **`order.py`:** Creates database records for orders, line items, and logs payment gateway logs.
- **`wishlist.py`:** Syncs cart and wishlist items to database records, merging guest session items during login.

### 6.2 Views (UI Templates)
- **`base.html`:** The master layouts containing navigational links, search forms, and badge context counts.
- **`index.html`:** Landing spotlights for featured watches, new arrivals, and client reviews.
- **`store/collection.html`:** Grid layouts for watches with sidebar filters and sort options.
- **`cart/checkout.html`:** Customer addresses and payment simulators.
- **`customer/invoice.html`:** Minimalist high-contrast layout designed for print-friendly receipts.

### 6.3 Controllers (Flask Routes)
- **`routes/auth.py`:** Maps registrations, logins, and logouts.
- **`routes/main.py`:** Maps homepages, dashboards, and profile editing endpoints.
- **`routes/store.py`:** Directs details page logs and bookmark toggle buttons.
- **`routes/cart.py`:** Manages quantity increments, tax calculations, and payment validations.
- **`routes/admin.py`:** Manages administration dashboards, CRUD controllers, and order status updates.
