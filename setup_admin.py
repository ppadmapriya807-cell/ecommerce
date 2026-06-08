#!/usr/bin/env python3
"""
setup_admin.py
──────────────────────────────────────────────────────
Interactive script to create the initial admin account
and optionally seed the database with sample products.

Usage:
    python setup_admin.py
──────────────────────────────────────────────────────
"""
import sys
import os
import getpass

# Load environment from .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import MySQLdb
from werkzeug.security import generate_password_hash

# ── Database connection ───────────────────────────────────
def get_connection():
    return MySQLdb.connect(
        host=os.environ.get('MYSQL_HOST', 'localhost'),
        user=os.environ.get('MYSQL_USER', 'root'),
        passwd=os.environ.get('MYSQL_PASSWORD', ''),
        db=os.environ.get('MYSQL_DB', 'ecommerce_db'),
        charset='utf8mb4',
    )

def setup_admin():
    print("\n" + "═" * 50)
    print("  NexShop — Admin Setup")
    print("═" * 50)

    username = input("\nAdmin username [admin]: ").strip() or 'admin'
    email    = input("Admin email [admin@store.com]: ").strip() or 'admin@store.com'
    password = getpass.getpass("Admin password: ")
    if not password:
        print("❌ Password cannot be empty.")
        sys.exit(1)
    confirm  = getpass.getpass("Confirm password: ")
    if password != confirm:
        print("❌ Passwords do not match.")
        sys.exit(1)

    hashed = generate_password_hash(password)

    try:
        conn = get_connection()
        cur  = conn.cursor()

        # Upsert admin user
        cur.execute("SELECT id FROM users WHERE email=%s OR username=%s", (email, username))
        existing = cur.fetchone()
        if existing:
            cur.execute(
                "UPDATE users SET password=%s, role='admin' WHERE email=%s OR username=%s",
                (hashed, email, username)
            )
            print(f"\n✅ Admin user '{username}' updated successfully.")
        else:
            cur.execute(
                "INSERT INTO users (username, email, password, role, full_name) VALUES (%s,%s,%s,'admin','Store Admin')",
                (username, email, hashed)
            )
            print(f"\n✅ Admin user '{username}' created successfully.")

        conn.commit()
        cur.close()
        conn.close()

    except MySQLdb.Error as e:
        print(f"\n❌ Database error: {e}")
        print("   Make sure MySQL is running and your .env is configured correctly.")
        sys.exit(1)

    print(f"\n🚀 Login at: http://localhost:5000/login")
    print(f"   Email   : {email}")
    print(f"   Password: (as entered)")
    print("═" * 50 + "\n")


def seed_sample_data():
    print("\nSeed sample categories and products? [y/N]: ", end='')
    if input().strip().lower() != 'y':
        return

    categories = [
        'Electronics', 'Clothing', 'Books', 'Home & Garden',
        'Sports', 'Beauty', 'Toys', 'Automotive'
    ]

    products = [
        ('Wireless Bluetooth Headphones', 'Premium sound quality with active noise cancellation. 30-hour battery life.', 79.99, 50, 'Electronics'),
        ('Smart Watch Pro', 'Track fitness, receive notifications. Water resistant AMOLED display.', 149.99, 30, 'Electronics'),
        ('4K Ultra HD Monitor', '27-inch IPS panel with HDR support, 144Hz for gaming and productivity.', 349.99, 15, 'Electronics'),
        ('Mechanical Keyboard', 'RGB backlit with tactile switches. USB-C connectivity.', 89.99, 40, 'Electronics'),
        ('USB-C Hub 7-in-1', 'HDMI, USB 3.0, SD card, PD charging. Compatible with all laptops.', 45.99, 60, 'Electronics'),
        ("Men's Classic T-Shirt", '100% premium cotton, machine washable, multiple colors available.', 24.99, 100, 'Clothing'),
        ("Women's Running Shoes", 'Lightweight, breathable with extra cushioning for long-distance comfort.', 69.99, 60, 'Clothing'),
        ('Denim Jacket', 'Stylish slim-fit denim jacket, perfect for casual outings.', 59.99, 35, 'Clothing'),
        ('Hoodie Unisex', 'Soft fleece lining, kangaroo pocket, relaxed fit.', 49.99, 45, 'Clothing'),
        ('Python Programming Guide', 'Comprehensive guide for beginners and advanced users.', 34.99, 80, 'Books'),
        ('The Art of Design Thinking', 'Learn design thinking used by top companies worldwide.', 29.99, 55, 'Books'),
        ('Clean Code', 'A handbook of agile software craftsmanship by Robert C. Martin.', 39.99, 40, 'Books'),
        ('Indoor Plant Set (3-Pack)', 'Beautiful low-maintenance succulents for home or office.', 39.99, 25, 'Home & Garden'),
        ('Scented Candle Set', 'Set of 4 premium soy candles with calming aromas.', 34.99, 50, 'Home & Garden'),
        ('Yoga Mat Premium', 'Non-slip eco-friendly mat with alignment lines, extra thick.', 49.99, 45, 'Sports'),
        ('Protein Shaker Bottle', 'Leak-proof with mixing ball, 28oz capacity.', 14.99, 90, 'Sports'),
        ('Resistance Bands Set', '5 levels of resistance, perfect for home workouts.', 24.99, 70, 'Sports'),
        ('Vitamin C Serum', 'Brightening face serum with 20% Vitamin C + hyaluronic acid.', 29.99, 55, 'Beauty'),
        ('Moisturiser SPF 50', 'Daily moisturiser with broad-spectrum sun protection.', 19.99, 65, 'Beauty'),
    ]

    try:
        conn = get_connection()
        cur  = conn.cursor()

        # Insert categories
        cat_map = {}
        for cat in categories:
            try:
                cur.execute("INSERT INTO categories (category_name) VALUES (%s)", (cat,))
                cat_map[cat] = cur.lastrowid
            except MySQLdb.IntegrityError:
                cur.execute("SELECT id FROM categories WHERE category_name=%s", (cat,))
                cat_map[cat] = cur.fetchone()[0]

        # Insert products
        count = 0
        for name, desc, price, stock, cat_name in products:
            cat_id = cat_map.get(cat_name)
            cur.execute(
                "SELECT id FROM products WHERE name=%s", (name,)
            )
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO products (name, description, price, stock, category_id) VALUES (%s,%s,%s,%s,%s)",
                    (name, desc, price, stock, cat_id)
                )
                count += 1

        conn.commit()
        cur.close()
        conn.close()
        print(f"✅ Seeded {len(categories)} categories and {count} products.")

    except MySQLdb.Error as e:
        print(f"❌ Seed error: {e}")


if __name__ == '__main__':
    setup_admin()
    seed_sample_data()
