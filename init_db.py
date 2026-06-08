#!/usr/bin/env python3
"""
init_db.py
──────────────────────────────────────────────────────
Initialises the MySQL database: creates all tables and
inserts sample data.  Run once before first launch.

Usage:
    python init_db.py
──────────────────────────────────────────────────────
"""
import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import MySQLdb
from werkzeug.security import generate_password_hash

HOST   = os.environ.get('MYSQL_HOST',     'localhost')
USER   = os.environ.get('MYSQL_USER',     'root')
PASSWD = os.environ.get('MYSQL_PASSWORD', '')
DB     = os.environ.get('MYSQL_DB',       'ecommerce_db')

DDL = """
CREATE TABLE IF NOT EXISTS users (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    username   VARCHAR(80)  NOT NULL UNIQUE,
    email      VARCHAR(120) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    role       ENUM('user','admin') DEFAULT 'user',
    is_blocked TINYINT(1)  DEFAULT 0,
    full_name  VARCHAR(150),
    phone      VARCHAR(20),
    address    TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(200) NOT NULL,
    description TEXT,
    price       DECIMAL(10,2) NOT NULL,
    stock       INT DEFAULT 0,
    image       VARCHAR(255),
    category_id INT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS cart (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT NOT NULL DEFAULT 1,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_cart_item (user_id, product_id)
);

CREATE TABLE IF NOT EXISTS orders (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    user_id          INT NOT NULL,
    total_amount     DECIMAL(10,2) NOT NULL,
    status           ENUM('Pending','Processing','Shipped','Delivered','Cancelled') DEFAULT 'Pending',
    shipping_name    VARCHAR(150),
    shipping_address TEXT,
    shipping_city    VARCHAR(100),
    shipping_state   VARCHAR(100),
    shipping_zip     VARCHAR(20),
    shipping_phone   VARCHAR(20),
    order_date       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS order_items (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    order_id     INT NOT NULL,
    product_id   INT,
    product_name VARCHAR(200),
    quantity     INT NOT NULL,
    price        DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES orders(id)   ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
);
"""

CATEGORIES = [
    'Electronics', 'Clothing', 'Books', 'Home & Garden',
    'Sports', 'Beauty', 'Toys', 'Automotive'
]

PRODUCTS = [
    ('Wireless Bluetooth Headphones', 'Premium sound quality with active noise cancellation. 30-hour battery life, comfortable over-ear design.', 79.99, 50, 'Electronics'),
    ('Smart Watch Pro', 'Track fitness, receive notifications, and more. Water resistant with AMOLED display.', 149.99, 30, 'Electronics'),
    ('4K Ultra HD Monitor', '27-inch IPS panel with HDR support, 144Hz refresh rate for gaming and productivity.', 349.99, 15, 'Electronics'),
    ('Mechanical Keyboard', 'RGB backlit mechanical keyboard with tactile switches. USB-C connectivity.', 89.99, 40, 'Electronics'),
    ('USB-C Hub 7-in-1', 'HDMI 4K, 3× USB 3.0, SD/MicroSD, 100W PD charging. Universal compatibility.', 45.99, 60, 'Electronics'),
    ('True Wireless Earbuds', '6hr playback + 24hr case. IPX5 waterproof, touch controls, low-latency mode.', 59.99, 75, 'Electronics'),
    ("Men's Classic T-Shirt", '100% premium cotton, available in 8 colours. Preshrunk, machine washable.', 24.99, 100, 'Clothing'),
    ("Women's Running Shoes", 'Lightweight, breathable upper with responsive foam midsole for long-distance comfort.', 69.99, 60, 'Clothing'),
    ('Denim Jacket', 'Slim-fit denim jacket with two chest pockets. Perfect for casual outings.', 59.99, 35, 'Clothing'),
    ('Unisex Fleece Hoodie', 'Soft brushed fleece interior, kangaroo pocket, dropped shoulders, relaxed fit.', 49.99, 45, 'Clothing'),
    ('Python Programming Guide', 'Comprehensive Python guide from variables to async/await. 600+ pages.', 34.99, 80, 'Books'),
    ('The Art of Design Thinking', 'Learn design thinking methodologies used by Apple, IDEO, and Google.', 29.99, 55, 'Books'),
    ('Clean Code', 'A handbook of agile software craftsmanship — the industry classic by R. C. Martin.', 39.99, 40, 'Books'),
    ('Indoor Succulent Set (3-Pack)', 'Hand-potted low-maintenance succulents perfect for desks and windowsills.', 39.99, 25, 'Home & Garden'),
    ('Aromatherapy Candle Set', '4 premium soy wax candles — lavender, vanilla, cedarwood, eucalyptus.', 34.99, 50, 'Home & Garden'),
    ('Bamboo Cutting Board Set', 'Set of 3 FSC-certified bamboo boards with juice groove and grip feet.', 44.99, 30, 'Home & Garden'),
    ('Yoga Mat Premium', 'Non-slip eco-TPE mat, 6mm thick, alignment lines, carry strap included.', 49.99, 45, 'Sports'),
    ('Protein Shaker Bottle', 'Leak-proof Tritan shaker with stainless mixer ball and measurement marks. 28oz.', 14.99, 90, 'Sports'),
    ('Resistance Bands Set (5-Pack)', 'Natural latex bands, 10–50 lb resistance levels, door anchor + handles included.', 24.99, 70, 'Sports'),
    ('Adjustable Dumbbell 20kg', 'Quick-select dial adjusts from 2 to 20 kg in 2 kg increments. Space-saving.', 129.99, 12, 'Sports'),
    ('Vitamin C Brightening Serum', '20% Vitamin C + 1% Vitamin E + hyaluronic acid. Dermatologist tested.', 29.99, 55, 'Beauty'),
    ('SPF 50 Daily Moisturiser', 'Lightweight broad-spectrum sunscreen + moisturiser. Non-comedogenic, fragrance-free.', 19.99, 65, 'Beauty'),
]


def run():
    print("\n" + "═" * 55)
    print("  NexShop — Database Initialiser")
    print("═" * 55)

    # Connect without specifying DB first to allow CREATE DATABASE
    try:
        root_conn = MySQLdb.connect(host=HOST, user=USER, passwd=PASSWD, charset='utf8mb4')
        root_cur  = root_conn.cursor()
        root_cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        root_conn.commit()
        root_cur.close()
        root_conn.close()
        print(f"✅ Database '{DB}' ready.")
    except MySQLdb.Error as e:
        print(f"❌ Could not create database: {e}")
        sys.exit(1)

    try:
        conn = MySQLdb.connect(host=HOST, user=USER, passwd=PASSWD, db=DB, charset='utf8mb4')
        cur  = conn.cursor()

        # Create tables
        for statement in DDL.strip().split(';'):
            statement = statement.strip()
            if statement:
                cur.execute(statement)
        conn.commit()
        print("✅ Tables created (or already exist).")

        # Seed categories
        cat_map = {}
        for cat in CATEGORIES:
            try:
                cur.execute("INSERT INTO categories (category_name) VALUES (%s)", (cat,))
                cat_map[cat] = cur.lastrowid
            except MySQLdb.IntegrityError:
                cur.execute("SELECT id FROM categories WHERE category_name=%s", (cat,))
                cat_map[cat] = cur.fetchone()[0]
        conn.commit()
        print(f"✅ {len(CATEGORIES)} categories seeded.")

        # Seed products
        inserted = 0
        for name, desc, price, stock, cat_name in PRODUCTS:
            cat_id = cat_map.get(cat_name)
            cur.execute("SELECT id FROM products WHERE name=%s", (name,))
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO products (name, description, price, stock, category_id) VALUES (%s,%s,%s,%s,%s)",
                    (name, desc, price, stock, cat_id)
                )
                inserted += 1
        conn.commit()
        print(f"✅ {inserted} products seeded.")

        # Seed admin user
        cur.execute("SELECT id FROM users WHERE username='admin'")
        if not cur.fetchone():
            hashed = generate_password_hash('admin123')
            cur.execute(
                "INSERT INTO users (username, email, password, role, full_name) VALUES (%s,%s,%s,'admin','Store Admin')",
                ('admin', 'admin@nexshop.com', hashed)
            )
            conn.commit()
            print("✅ Admin user created  →  admin@nexshop.com / admin123")
        else:
            print("ℹ️  Admin user already exists — skipped.")

        cur.close()
        conn.close()

    except MySQLdb.Error as e:
        print(f"❌ Database error: {e}")
        sys.exit(1)

    print("\n🚀 Setup complete!  Run:  python app.py")
    print("   Admin login:  http://localhost:5000/login")
    print("   Email   :  admin@nexshop.com")
    print("   Password:  admin123")
    print("═" * 55 + "\n")


if __name__ == '__main__':
    run()
