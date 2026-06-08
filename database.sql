-- ============================================================
-- E-Commerce Database Schema
-- Database: ecommerce_db
-- ============================================================

CREATE DATABASE IF NOT EXISTS ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce_db;

-- ============================================================
-- TABLES
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') DEFAULT 'user',
    is_blocked TINYINT(1) DEFAULT 0,
    full_name VARCHAR(150),
    phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    stock INT DEFAULT 0,
    image VARCHAR(255),
    category_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS cart (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY unique_cart_item (user_id, product_id)
);

CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    status ENUM('Pending','Processing','Shipped','Delivered','Cancelled') DEFAULT 'Pending',
    shipping_name VARCHAR(150),
    shipping_address TEXT,
    shipping_city VARCHAR(100),
    shipping_state VARCHAR(100),
    shipping_zip VARCHAR(20),
    shipping_phone VARCHAR(20),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT,
    product_name VARCHAR(200),
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
);

-- ============================================================
-- SAMPLE DATA
-- ============================================================

-- Admin user (password: admin123)
INSERT INTO users (username, email, password, role, full_name) VALUES
('admin', 'admin@store.com', 'scrypt:32768:8:1$salt$hash', 'admin', 'Store Admin');

-- Note: Run the following Python snippet to generate a real hashed password:
-- from werkzeug.security import generate_password_hash
-- print(generate_password_hash('admin123'))
-- Then UPDATE users SET password='<hash>' WHERE username='admin';

-- Categories
INSERT INTO categories (category_name) VALUES
('Electronics'),
('Clothing'),
('Books'),
('Home & Garden'),
('Sports'),
('Beauty'),
('Toys'),
('Automotive');

-- Sample Products
INSERT INTO products (name, description, price, stock, image, category_id) VALUES
('Wireless Bluetooth Headphones', 'Premium sound quality with active noise cancellation. 30-hour battery life, comfortable over-ear design.', 79.99, 50, NULL, 1),
('Smart Watch Pro', 'Track fitness, receive notifications, and more. Water resistant with AMOLED display.', 149.99, 30, NULL, 1),
('4K Ultra HD Monitor', '27-inch IPS panel with HDR support, 144Hz refresh rate for gaming and productivity.', 349.99, 15, NULL, 1),
('Mechanical Keyboard', 'RGB backlit mechanical keyboard with tactile switches. USB-C connectivity.', 89.99, 40, NULL, 1),
('Men\'s Classic T-Shirt', '100% premium cotton, available in multiple colors. Machine washable.', 24.99, 100, NULL, 2),
('Women\'s Running Shoes', 'Lightweight, breathable running shoes with extra cushioning for long-distance comfort.', 69.99, 60, NULL, 2),
('Denim Jacket', 'Stylish slim-fit denim jacket. Perfect for casual outings.', 59.99, 35, NULL, 2),
('Python Programming Guide', 'Comprehensive guide to Python programming for beginners and advanced users.', 34.99, 80, NULL, 3),
('The Art of Design Thinking', 'Learn design thinking methodologies used by top companies worldwide.', 29.99, 55, NULL, 3),
('Indoor Plant Set (3-Pack)', 'Beautiful low-maintenance succulents perfect for home or office.', 39.99, 25, NULL, 4),
('Yoga Mat Premium', 'Non-slip, eco-friendly yoga mat with alignment lines. Extra thick for joint support.', 49.99, 45, NULL, 5),
('Protein Shaker Bottle', 'Leak-proof shaker bottle with mixing ball. 28oz capacity.', 14.99, 90, NULL, 5);
UPDATE products
SET price = price * 83;