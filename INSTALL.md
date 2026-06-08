# NexShop — Complete Installation Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Quick Start (Recommended)](#quick-start)
3. [Manual Installation](#manual-installation)
4. [Database Setup](#database-setup)
5. [Environment Configuration](#environment-configuration)
6. [Running the App](#running-the-app)
7. [First Login](#first-login)
8. [Deployment](#deployment)
9. [Troubleshooting](#troubleshooting)

---

## 1. Prerequisites

| Tool | Version | Download |
|------|---------|----------|
| Python | 3.10 + | https://python.org |
| MySQL | 8.0 + | https://dev.mysql.com/downloads/ |
| pip | latest | bundled with Python |
| Git (optional) | any | https://git-scm.com |

**Ubuntu/Debian** — install MySQL client headers first:
```bash
sudo apt update
sudo apt install python3-dev default-libmysqlclient-dev build-essential pkg-config
```

**macOS** (Homebrew):
```bash
brew install mysql pkg-config
```

**Windows** — install MySQL Server with the installer; mysqlclient wheel is bundled in pip.

---

## 2. Quick Start (Recommended)

**macOS / Linux:**
```bash
cd ecommerce_app
bash run.sh
```

**Windows:**
```
cd ecommerce_app
run.bat
```

The script will:
1. Create a virtual environment
2. Install all dependencies
3. Copy `.env.example` → `.env` (edit this!)
4. Run `init_db.py` to create tables + seed data
5. Launch the Flask dev server

---

## 3. Manual Installation

```bash
# Clone or extract the project
cd ecommerce_app

# Create virtual environment
python -m venv venv

# Activate — macOS/Linux
source venv/bin/activate

# Activate — Windows
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 4. Database Setup

### Option A — Using init_db.py (easiest)
```bash
# Make sure MySQL is running and .env is configured
python init_db.py
```
This creates the `ecommerce_db` database, all tables, 22 sample products, 8 categories, and an admin user.

### Option B — Using the SQL file
```bash
mysql -u root -p < database.sql
```
Then manually hash and insert the admin password (see README).

### Option C — MySQL Workbench
1. Open MySQL Workbench
2. Connect to your server
3. File → Open SQL Script → select `database.sql`
4. Execute (lightning bolt icon)

---

## 5. Environment Configuration

```bash
cp .env.example .env
```

Edit `.env`:
```ini
SECRET_KEY=change-this-to-a-long-random-string-abc123xyz
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_root_password
MYSQL_DB=ecommerce_db
```

**Generating a secure SECRET_KEY:**
```python
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 6. Running the App

**Development:**
```bash
python app.py
```
Runs on http://localhost:5000 with debug mode.

**Production (local):**
```bash
gunicorn wsgi:application --bind 0.0.0.0:5000 --workers 2
```

---

## 7. First Login

After `init_db.py` runs:

| URL | Credentials |
|-----|-------------|
| http://localhost:5000 | — (public) |
| http://localhost:5000/login | admin@nexshop.com / admin123 |
| http://localhost:5000/admin | (after admin login) |

**Change the admin password immediately** via Profile → Change Password.

---

## 8. Deployment

### Render (Free tier available)

1. Push project to GitHub
2. Log in to https://render.com → New → Web Service
3. Connect your repo
4. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn wsgi:application --bind 0.0.0.0:$PORT --workers 2`
5. Add Environment Variables (from your `.env`)
6. Add a MySQL database:
   - New → MySQL (or use PlanetScale / Railway MySQL)
   - Copy connection details into env vars
7. Deploy

### Railway

1. Push to GitHub
2. https://railway.app → New Project → Deploy from GitHub
3. Add a MySQL plugin → copy `MYSQL_URL` parts to env vars
4. Railway auto-detects `railway.json` and `nixpacks.toml`
5. Deploy

### PythonAnywhere (Free tier available)

1. Upload files via the Files tab (or clone from GitHub using Bash console)
2. Databases tab → Create MySQL database → note username and hostname
3. Open MySQL console, paste contents of `database.sql`
4. Web tab → Add a new web app → Flask → Python 3.11
5. Edit the WSGI config file (link on Web tab) — use `pythonanywhere_wsgi.py` as template
6. Virtualenv section → `/home/YOUR_USER/ecommerce_app/venv`
7. Reload

---

## 9. Troubleshooting

### `MySQLdb._exceptions.OperationalError: (2002, ...)`
MySQL server isn't running.
```bash
# macOS
brew services start mysql

# Linux
sudo systemctl start mysql

# Windows
net start MySQL80
```

### `ModuleNotFoundError: No module named 'MySQLdb'`
```bash
pip install mysqlclient
# If that fails on Linux:
sudo apt install python3-dev default-libmysqlclient-dev
pip install mysqlclient
```

### `Access denied for user 'root'@'localhost'`
Wrong password in `.env`. Reset MySQL root:
```sql
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
FLUSH PRIVILEGES;
```

### Images not uploading
Check `static/uploads/` directory exists and is writable:
```bash
mkdir -p static/uploads
chmod 755 static/uploads
```

### Port 5000 already in use
```bash
# Find and kill process
lsof -ti :5000 | xargs kill -9
# Or change port in app.py:
app.run(debug=True, port=5001)
```

### Flask `SECRET_KEY` warning
Set a real key in `.env` — never use the default in production.

---

## File Reference

| File | Purpose |
|------|---------|
| `app.py` | All Flask routes and API endpoints |
| `config.py` | App configuration from env vars |
| `init_db.py` | One-time DB setup + sample data seeder |
| `setup_admin.py` | Interactive admin user creator |
| `wsgi.py` | Production WSGI entry point |
| `database.sql` | Raw SQL schema + sample data |
| `Procfile` | Heroku/Render/Railway process file |
| `render.yaml` | Render deployment config |
| `railway.json` | Railway deployment config |
| `nixpacks.toml` | Railway build config (MySQL headers) |
| `pythonanywhere_wsgi.py` | PythonAnywhere WSGI template |
| `run.sh` / `run.bat` | Quick-start scripts |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |
