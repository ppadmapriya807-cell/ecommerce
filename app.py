import pymysql
pymysql.install_as_MySQLdb()

import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

mysql = MySQL(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ============================================================
# HELPERS
# ============================================================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login.', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated

def get_cart_count():
    if 'user_id' not in session:
        return 0
    cur = mysql.connection.cursor()
    cur.execute("SELECT SUM(quantity) as total FROM cart WHERE user_id=%s", (session['user_id'],))
    row = cur.fetchone()
    cur.close()
    return int(row['total']) if row and row['total'] else 0

@app.context_processor
def inject_cart_count():
    return dict(cart_count=get_cart_count())

# ============================================================
# AUTH ROUTES
# ============================================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not all([username, email, password, confirm]):
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('register.html')

        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email=%s OR username=%s", (email, username))
        existing = cur.fetchone()
        if existing:
            flash('Email or username already exists.', 'danger')
            cur.close()
            return render_template('register.html')

        hashed = generate_password_hash(password)
        cur.execute("INSERT INTO users (username, email, password, role) VALUES (%s,%s,%s,'user')",
                    (username, email, hashed))
        mysql.connection.commit()
        cur.close()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user['password'], password):
            if user['is_blocked']:
                flash('Your account has been blocked. Contact support.', 'danger')
                return render_template('login.html')
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f"Welcome back, {user['username']}!", 'success')
            return redirect(url_for('admin_dashboard') if user['role'] == 'admin' else url_for('home'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

# ============================================================
# PUBLIC ROUTES
# ============================================================

@app.route('/')
def home():
    cur = mysql.connection.cursor()
    cur.execute("SELECT p.*, c.category_name FROM products p LEFT JOIN categories c ON p.category_id=c.id ORDER BY p.created_at DESC LIMIT 8")
    featured = cur.fetchall()
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()
    cur.close()
    return render_template('home.html', featured=featured, categories=categories)


@app.route('/products')
def products():
    search = request.args.get('search', '').strip()
    category_id = request.args.get('category', '')
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()

    query = "SELECT p.*, c.category_name FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE 1=1"
    params = []
    if search:
        query += " AND (p.name LIKE %s OR p.description LIKE %s)"
        params += [f'%{search}%', f'%{search}%']
    if category_id:
        query += " AND p.category_id=%s"
        params.append(category_id)
    query += " ORDER BY p.created_at DESC"
    cur.execute(query, params)
    products_list = cur.fetchall()
    cur.close()
    return render_template('products.html', products=products_list, categories=categories,
                           search=search, selected_category=category_id)


@app.route('/product/<int:product_id>')
def product_details(product_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT p.*, c.category_name FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE p.id=%s", (product_id,))
    product = cur.fetchone()
    cur.close()
    if not product:
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))
    return render_template('product_details.html', product=product)

# ============================================================
# CART ROUTES
# ============================================================

@app.route('/cart')
@login_required
def cart():
    cur = mysql.connection.cursor()
    cur.execute("""SELECT c.id, c.quantity, p.id as product_id, p.name, p.price, p.image, p.stock
                   FROM cart c JOIN products p ON c.product_id=p.id
                   WHERE c.user_id=%s""", (session['user_id'],))
    items = cur.fetchall()
    cur.close()
    total = sum(i['price'] * i['quantity'] for i in items)
    return render_template('cart.html', items=items, total=total)


@app.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    quantity = int(request.form.get('quantity', 1))
    cur = mysql.connection.cursor()
    cur.execute("SELECT stock FROM products WHERE id=%s", (product_id,))
    product = cur.fetchone()
    if not product or product['stock'] < quantity:
        flash('Insufficient stock.', 'danger')
        cur.close()
        return redirect(url_for('product_details', product_id=product_id))
    cur.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE quantity=quantity+%s",
                (session['user_id'], product_id, quantity, quantity))
    mysql.connection.commit()
    cur.close()
    flash('Added to cart!', 'success')
    return redirect(request.referrer or url_for('cart'))


@app.route('/cart/update/<int:cart_id>', methods=['POST'])
@login_required
def update_cart(cart_id):
    quantity = int(request.form.get('quantity', 1))
    cur = mysql.connection.cursor()
    if quantity <= 0:
        cur.execute("DELETE FROM cart WHERE id=%s AND user_id=%s", (cart_id, session['user_id']))
    else:
        cur.execute("UPDATE cart SET quantity=%s WHERE id=%s AND user_id=%s", (quantity, cart_id, session['user_id']))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('cart'))


@app.route('/cart/remove/<int:cart_id>')
@login_required
def remove_from_cart(cart_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM cart WHERE id=%s AND user_id=%s", (cart_id, session['user_id']))
    mysql.connection.commit()
    cur.close()
    flash('Item removed from cart.', 'info')
    return redirect(url_for('cart'))

# ============================================================
# CHECKOUT & ORDERS
# ============================================================

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cur = mysql.connection.cursor()
    cur.execute("""SELECT c.id, c.quantity, p.id as product_id, p.name, p.price, p.image, p.stock
                   FROM cart c JOIN products p ON c.product_id=p.id
                   WHERE c.user_id=%s""", (session['user_id'],))
    items = cur.fetchall()
    if not items:
        flash('Your cart is empty.', 'warning')
        cur.close()
        return redirect(url_for('cart'))
    total = sum(i['price'] * i['quantity'] for i in items)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        address = request.form.get('address', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        zipcode = request.form.get('zip', '').strip()
        phone = request.form.get('phone', '').strip()

        if not all([name, address, city, state, zipcode, phone]):
            flash('Please fill all shipping details.', 'danger')
            cur.close()
            return render_template('checkout.html', items=items, total=total)

        # Create order
        cur.execute("""INSERT INTO orders (user_id, total_amount, status, shipping_name, shipping_address,
                       shipping_city, shipping_state, shipping_zip, shipping_phone)
                       VALUES (%s,%s,'Pending',%s,%s,%s,%s,%s,%s)""",
                    (session['user_id'], total, name, address, city, state, zipcode, phone))
        order_id = cur.lastrowid

        for item in items:
            cur.execute("INSERT INTO order_items (order_id, product_id, product_name, quantity, price) VALUES (%s,%s,%s,%s,%s)",
                        (order_id, item['product_id'], item['name'], item['quantity'], item['price']))
            cur.execute("UPDATE products SET stock=stock-%s WHERE id=%s", (item['quantity'], item['product_id']))

        cur.execute("DELETE FROM cart WHERE user_id=%s", (session['user_id'],))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('order_confirmation', order_id=order_id))

    cur.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
    user = cur.fetchone()
    cur.close()
    return render_template('checkout.html', items=items, total=total, user=user)


@app.route('/order/confirmation/<int:order_id>')
@login_required
def order_confirmation(order_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM orders WHERE id=%s AND user_id=%s", (order_id, session['user_id']))
    order = cur.fetchone()
    cur.execute("SELECT * FROM order_items WHERE order_id=%s", (order_id,))
    items = cur.fetchall()
    cur.close()
    if not order:
        return redirect(url_for('home'))
    return render_template('order_confirmation.html', order=order, items=items)


@app.route('/orders')
@login_required
def orders():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM orders WHERE user_id=%s ORDER BY order_date DESC", (session['user_id'],))
    orders_list = cur.fetchall()
    cur.close()
    return render_template('orders.html', orders=orders_list)


@app.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM orders WHERE id=%s AND user_id=%s", (order_id, session['user_id']))
    order = cur.fetchone()
    if not order:
        flash('Order not found.', 'danger')
        return redirect(url_for('orders'))
    cur.execute("SELECT * FROM order_items WHERE order_id=%s", (order_id,))
    items = cur.fetchall()
    cur.close()
    return render_template('order_detail.html', order=order, items=items)

# ============================================================
# USER PROFILE
# ============================================================

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_profile':
            full_name = request.form.get('full_name', '').strip()
            phone = request.form.get('phone', '').strip()
            address = request.form.get('address', '').strip()
            cur.execute("UPDATE users SET full_name=%s, phone=%s, address=%s WHERE id=%s",
                        (full_name, phone, address, session['user_id']))
            mysql.connection.commit()
            flash('Profile updated!', 'success')
        elif action == 'change_password':
            current = request.form.get('current_password', '')
            new_pass = request.form.get('new_password', '')
            confirm = request.form.get('confirm_password', '')
            cur.execute("SELECT password FROM users WHERE id=%s", (session['user_id'],))
            user = cur.fetchone()
            if not check_password_hash(user['password'], current):
                flash('Current password is incorrect.', 'danger')
            elif new_pass != confirm:
                flash('New passwords do not match.', 'danger')
            elif len(new_pass) < 6:
                flash('Password must be at least 6 characters.', 'danger')
            else:
                cur.execute("UPDATE users SET password=%s WHERE id=%s",
                            (generate_password_hash(new_pass), session['user_id']))
                mysql.connection.commit()
                flash('Password changed successfully!', 'success')

    cur.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
    user = cur.fetchone()
    cur.execute("SELECT * FROM orders WHERE user_id=%s ORDER BY order_date DESC LIMIT 5", (session['user_id'],))
    recent_orders = cur.fetchall()
    cur.close()
    return render_template('profile.html', user=user, recent_orders=recent_orders)

# ============================================================
# ADMIN ROUTES
# ============================================================

@app.route('/admin')
@admin_required
def admin_dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) as total FROM users WHERE role='user'")
    total_users = cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) as total FROM products")
    total_products = cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) as total FROM orders")
    total_orders = cur.fetchone()['total']
    cur.execute("SELECT COALESCE(SUM(total_amount),0) as revenue FROM orders WHERE status != 'Cancelled'")
    revenue = cur.fetchone()['revenue']
    cur.execute("SELECT o.*, u.username FROM orders o JOIN users u ON o.user_id=u.id ORDER BY o.order_date DESC LIMIT 10")
    recent_orders = cur.fetchall()
    cur.execute("""SELECT status, COUNT(*) as count FROM orders GROUP BY status""")
    order_stats = cur.fetchall()
    cur.close()
    return render_template('admin/dashboard.html', total_users=total_users,
                           total_products=total_products, total_orders=total_orders,
                           revenue=revenue, recent_orders=recent_orders, order_stats=order_stats)


# --- Admin: Products ---

@app.route('/admin/products')
@admin_required
def admin_products():
    cur = mysql.connection.cursor()
    cur.execute("SELECT p.*, c.category_name FROM products p LEFT JOIN categories c ON p.category_id=c.id ORDER BY p.created_at DESC")
    products_list = cur.fetchall()
    cur.close()
    return render_template('admin/products.html', products=products_list)


@app.route('/admin/product/add', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', 0)
        stock = request.form.get('stock', 0)
        category_id = request.form.get('category_id') or None
        image_filename = None
        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_filename = f"{uuid.uuid4().hex}.{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
        cur.execute("INSERT INTO products (name, description, price, stock, image, category_id) VALUES (%s,%s,%s,%s,%s,%s)",
                    (name, description, price, stock, image_filename, category_id))
        mysql.connection.commit()
        cur.close()
        flash('Product added!', 'success')
        return redirect(url_for('admin_products'))
    cur.close()
    return render_template('admin/add_product.html', categories=categories)


@app.route('/admin/product/edit/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(product_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products WHERE id=%s", (product_id,))
    product = cur.fetchone()
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()
    if not product:
        flash('Product not found.', 'danger')
        cur.close()
        return redirect(url_for('admin_products'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', 0)
        stock = request.form.get('stock', 0)
        category_id = request.form.get('category_id') or None
        image_filename = product['image']
        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_filename = f"{uuid.uuid4().hex}.{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
        cur.execute("UPDATE products SET name=%s, description=%s, price=%s, stock=%s, image=%s, category_id=%s WHERE id=%s",
                    (name, description, price, stock, image_filename, category_id, product_id))
        mysql.connection.commit()
        cur.close()
        flash('Product updated!', 'success')
        return redirect(url_for('admin_products'))
    cur.close()
    return render_template('admin/edit_product.html', product=product, categories=categories)


@app.route('/admin/product/delete/<int:product_id>', methods=['POST'])
@admin_required
def admin_delete_product(product_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM products WHERE id=%s", (product_id,))
    mysql.connection.commit()
    cur.close()
    flash('Product deleted.', 'info')
    return redirect(url_for('admin_products'))


# --- Admin: Categories ---

@app.route('/admin/categories')
@admin_required
def admin_categories():
    cur = mysql.connection.cursor()
    cur.execute("SELECT c.*, COUNT(p.id) as product_count FROM categories c LEFT JOIN products p ON c.id=p.category_id GROUP BY c.id")
    categories = cur.fetchall()
    cur.close()
    return render_template('admin/categories.html', categories=categories)


@app.route('/admin/category/add', methods=['POST'])
@admin_required
def admin_add_category():
    name = request.form.get('name', '').strip()
    if name:
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO categories (category_name) VALUES (%s)", (name,))
        mysql.connection.commit()
        cur.close()
        flash('Category added!', 'success')
    return redirect(url_for('admin_categories'))


@app.route('/admin/category/edit/<int:cat_id>', methods=['POST'])
@admin_required
def admin_edit_category(cat_id):
    name = request.form.get('name', '').strip()
    if name:
        cur = mysql.connection.cursor()
        cur.execute("UPDATE categories SET category_name=%s WHERE id=%s", (name, cat_id))
        mysql.connection.commit()
        cur.close()
        flash('Category updated!', 'success')
    return redirect(url_for('admin_categories'))


@app.route('/admin/category/delete/<int:cat_id>', methods=['POST'])
@admin_required
def admin_delete_category(cat_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM categories WHERE id=%s", (cat_id,))
    mysql.connection.commit()
    cur.close()
    flash('Category deleted.', 'info')
    return redirect(url_for('admin_categories'))


# --- Admin: Orders ---

@app.route('/admin/orders')
@admin_required
def admin_orders():
    cur = mysql.connection.cursor()
    status_filter = request.args.get('status', '')
    query = "SELECT o.*, u.username FROM orders o JOIN users u ON o.user_id=u.id"
    params = []
    if status_filter:
        query += " WHERE o.status=%s"
        params.append(status_filter)
    query += " ORDER BY o.order_date DESC"
    cur.execute(query, params)
    orders_list = cur.fetchall()
    cur.close()
    return render_template('admin/orders.html', orders=orders_list, status_filter=status_filter)


@app.route('/admin/order/<int:order_id>')
@admin_required
def admin_order_detail(order_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT o.*, u.username, u.email FROM orders o JOIN users u ON o.user_id=u.id WHERE o.id=%s", (order_id,))
    order = cur.fetchone()
    cur.execute("SELECT * FROM order_items WHERE order_id=%s", (order_id,))
    items = cur.fetchall()
    cur.close()
    return render_template('admin/order_detail.html', order=order, items=items)


@app.route('/admin/order/update/<int:order_id>', methods=['POST'])
@admin_required
def admin_update_order(order_id):
    status = request.form.get('status')
    if status in ['Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled']:
        cur = mysql.connection.cursor()
        cur.execute("UPDATE orders SET status=%s WHERE id=%s", (status, order_id))
        mysql.connection.commit()
        cur.close()
        flash('Order status updated!', 'success')
    return redirect(request.referrer or url_for('admin_orders'))


# --- Admin: Users ---

@app.route('/admin/users')
@admin_required
def admin_users():
    cur = mysql.connection.cursor()
    cur.execute("SELECT u.*, COUNT(o.id) as order_count FROM users u LEFT JOIN orders o ON u.id=o.user_id WHERE u.role='user' GROUP BY u.id ORDER BY u.created_at DESC")
    users_list = cur.fetchall()
    cur.close()
    return render_template('admin/users.html', users=users_list)


@app.route('/admin/user/toggle/<int:user_id>', methods=['POST'])
@admin_required
def admin_toggle_user(user_id):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET is_blocked = NOT is_blocked WHERE id=%s", (user_id,))
    mysql.connection.commit()
    cur.close()
    flash('User status updated.', 'info')
    return redirect(url_for('admin_users'))


@app.route('/admin/user/delete/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    if user_id == session['user_id']:
        flash('Cannot delete your own account.', 'danger')
        return redirect(url_for('admin_users'))
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
    mysql.connection.commit()
    cur.close()
    flash('User deleted.', 'info')
    return redirect(url_for('admin_users'))

# ============================================================
# API ENDPOINTS (JSON)
# ============================================================

@app.route('/api/products')
def api_products():
    cur = mysql.connection.cursor()
    cur.execute("SELECT p.*, c.category_name FROM products p LEFT JOIN categories c ON p.category_id=c.id ORDER BY p.id")
    products_list = cur.fetchall()
    cur.close()
    for p in products_list:
        p['price'] = float(p['price'])
        if p.get('created_at'):
            p['created_at'] = str(p['created_at'])
    return jsonify(products_list)


@app.route('/api/product/<int:product_id>')
def api_product(product_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT p.*, c.category_name FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE p.id=%s", (product_id,))
    product = cur.fetchone()
    cur.close()
    if not product:
        return jsonify({'error': 'Not found'}), 404
    product['price'] = float(product['price'])
    if product.get('created_at'):
        product['created_at'] = str(product['created_at'])
    return jsonify(product)


@app.route('/api/cart', methods=['GET'])
def api_cart():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    cur = mysql.connection.cursor()
    cur.execute("SELECT c.*, p.name, p.price FROM cart c JOIN products p ON c.product_id=p.id WHERE c.user_id=%s", (session['user_id'],))
    items = cur.fetchall()
    cur.close()
    for i in items:
        i['price'] = float(i['price'])
    return jsonify(items)


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

@app.errorhandler(403)
def forbidden(e):
    flash('Access denied.', 'danger')
    return redirect(url_for('home'))


# ============================================================
# ADDITIONAL API ENDPOINTS
# ============================================================

@app.route('/api/categories')
def api_categories():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM categories ORDER BY category_name")
    categories = cur.fetchall()
    cur.close()
    return jsonify(categories)


@app.route('/api/orders', methods=['GET'])
def api_orders():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    cur = mysql.connection.cursor()
    if session.get('role') == 'admin':
        cur.execute("SELECT o.*, u.username FROM orders o JOIN users u ON o.user_id=u.id ORDER BY o.order_date DESC")
    else:
        cur.execute("SELECT * FROM orders WHERE user_id=%s ORDER BY order_date DESC", (session['user_id'],))
    orders_list = cur.fetchall()
    cur.close()
    for o in orders_list:
        o['total_amount'] = float(o['total_amount'])
        if o.get('order_date'):
            o['order_date'] = str(o['order_date'])
    return jsonify(orders_list)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
