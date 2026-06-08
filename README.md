# ⬡ NexShop — Full-Stack E-Commerce Application

A complete, production-ready e-commerce web application built with **Flask**, **MySQL**, and **Bootstrap 5** featuring a dark mode UI, admin dashboard, shopping cart, order management, and more.

---

## ✨ Features

### User Features
- 🔐 Registration, Login, Logout with session management
- 🏠 Modern landing page with featured products
- 🛍️ Product catalog with search & category filter
- 📦 Product detail page with stock info
- 🛒 Shopping cart (add, update quantity, remove)
- 💳 Checkout with shipping details
- 📋 Order history & status tracking
- 👤 Profile management & password change

### Admin Features
- 📊 Dashboard with stats (users, products, orders, revenue)
- ➕ Full product CRUD with image upload
- 🗂️ Category management
- 📦 Order management with status updates
- 👥 User management (block/delete)

### Technical
- 🌙 Dark mode UI (Syne + DM Sans fonts)
- 📱 Fully responsive (mobile, tablet, desktop)
- 🔒 Password hashing (Werkzeug), SQL injection prevention
- 🔌 JSON REST API endpoints
- 🚀 Deployment-ready (Render, Railway, PythonAnywhere)

---

## 🗂️ Project Structure

```
ecommerce_app/
├── app.py                  # Main Flask app + all routes
├── config.py               # Configuration
├── requirements.txt        # Python dependencies
├── database.sql            # MySQL schema + sample data
├── .env.example            # Environment variables template
│
├── static/
│   ├── css/style.css       # Dark mode stylesheet
│   ├── js/script.js        # Frontend JavaScript
│   └── uploads/            # Product image uploads
│
└── templates/
    ├── base.html           # Base layout with navbar/footer
    ├── home.html           # Landing page
    ├── login.html
    ├── register.html
    ├── products.html       # Product catalog
    ├── product_details.html
    ├── cart.html
    ├── checkout.html
    ├── order_confirmation.html
    ├── orders.html
    ├── order_detail.html
    ├── profile.html
    └── admin/
        ├── base_admin.html
        ├── dashboard.html
        ├── products.html
        ├── add_product.html
        ├── edit_product.html
        ├── categories.html
        ├── orders.html
        ├── order_detail.html
        └── users.html
```

---

## 🚀 Installation Guide

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- pip

### Step 1: Clone / Extract the project

```bash
cd ecommerce_app
```

### Step 2: Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

> **Note for Ubuntu/Debian**: You may need `sudo apt install python3-dev default-libmysqlclient-dev build-essential` before installing mysqlclient.

### Step 4: Set up MySQL database

Log into MySQL and run:

```sql
mysql -u root -p < database.sql
```

Or manually:

```sql
CREATE DATABASE ecommerce_db;
mysql -u root -p ecommerce_db < database.sql
```

### Step 5: Create the admin user

Open a Python shell:

```python
from werkzeug.security import generate_password_hash
print(generate_password_hash('admin123'))
```

Then update in MySQL:

```sql
USE ecommerce_db;
UPDATE users SET password='<paste_hash_here>' WHERE username='admin';
```

Or insert fresh:

```sql
INSERT INTO users (username, email, password, role, full_name)
VALUES ('admin', 'admin@store.com', '<hash>', 'admin', 'Store Admin');
```

### Step 6: Configure environment variables

```bash
cp .env.example .env
# Edit .env with your MySQL credentials and secret key
```

### Step 7: Run the application

```bash
python app.py
```

Visit: **http://localhost:5000**

Admin panel: **http://localhost:5000/admin**
Admin credentials: `admin@store.com` / `admin123`

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List all products |
| GET | `/api/product/<id>` | Get product by ID |
| GET | `/api/cart` | Get current user's cart (auth) |
| POST | `/cart/add/<id>` | Add to cart |
| POST | `/cart/update/<id>` | Update quantity |
| GET | `/cart/remove/<id>` | Remove from cart |
| POST | `/checkout` | Place order |
| GET | `/orders` | User order history |

---

## ☁️ Deployment

### Render

1. Push code to GitHub
2. Create a new **Web Service** on Render
3. Set Build Command: `pip install -r requirements.txt`
4. Set Start Command: `gunicorn app:app`
5. Add Environment Variables from `.env`
6. Add a MySQL database (use Render's MySQL addon or external)

### Railway

1. Connect GitHub repo
2. Add a MySQL plugin
3. Set environment variables
4. Deploy — Railway auto-detects Flask with gunicorn

### PythonAnywhere

1. Upload files via Files tab
2. Create a MySQL database from the Databases tab
3. Run `database.sql` via MySQL console
4. Configure WSGI file to point to `app.py`
5. Set environment variables in the WSGI file

---

## 🔒 Security Notes

- Change `SECRET_KEY` to a long random string in production
- Use strong MySQL passwords
- Never commit `.env` to version control
- Consider adding HTTPS (handled by Render/Railway automatically)
- Rate limiting and CAPTCHA recommended for production login

---

## 📦 Sample Data

The `database.sql` file includes:
- 8 product categories (Electronics, Clothing, Books, etc.)
- 12 sample products with descriptions and pricing
- Admin user template

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python Flask 3.0 |
| Database | MySQL 8.0 |
| ORM | Flask-MySQLdb (raw SQL) |
| Auth | Werkzeug password hashing |
| Frontend | Bootstrap 5.3 + Vanilla JS |
| Fonts | Syne + DM Sans (Google Fonts) |
| Icons | Bootstrap Icons |
| Server | Gunicorn |

---

## 📄 License

MIT License — free to use and modify.
