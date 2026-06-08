#!/usr/bin/env bash
# ============================================================
# run.sh — NexShop quick-start script (macOS / Linux)
# Usage: bash run.sh
# ============================================================
set -e

VENV="venv"

echo ""
echo "  ⬡  NexShop — Quick Start"
echo "  ─────────────────────────────────"

# 1. Virtual environment
if [ ! -d "$VENV" ]; then
  echo "  → Creating virtual environment..."
  python3 -m venv $VENV
fi

source $VENV/bin/activate
echo "  ✓ Virtual environment active"

# 2. Dependencies
echo "  → Installing dependencies..."
pip install -q -r requirements.txt
echo "  ✓ Dependencies installed"

# 3. .env check
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo ""
  echo "  ⚠️  '.env' created from template."
  echo "     Edit it with your MySQL credentials before continuing."
  echo ""
  read -p "  Press Enter once you've updated .env..."
fi

# 4. Database init
echo "  → Initialising database..."
python init_db.py

# 5. Launch
echo ""
echo "  🚀 Starting NexShop on http://localhost:5000"
echo "  ─────────────────────────────────"
python app.py
