#!/usr/bin/env bash
# ============================================================
#  PhishSIM — One-Command Setup & Launch
#  Carlos Nyaruwata R223703H | Catholic University of Zimbabwe
# ============================================================
set -e

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
info()    { echo -e "${GREEN}[PhishSIM]${NC} $*"; }
warn()    { echo -e "${YELLOW}[PhishSIM]${NC} $*"; }
error()   { echo -e "${RED}[PhishSIM]${NC} $*"; exit 1; }

echo ""
echo "  ╔══════════════════════════════════════════╗"
echo "  ║  PhishSIM — Phishing Simulation Platform  ║"
echo "  ║  Carlos Nyaruwata R223703H  |  CUZ        ║"
echo "  ╚══════════════════════════════════════════╝"
echo ""

# ── Python check ──────────────────────────────────────────────
python3 --version >/dev/null 2>&1 || error "Python 3 not found. Install Python 3.11+."
PY=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
info "Python $PY detected"

# ── Virtualenv ────────────────────────────────────────────────
if [ ! -d "venv" ]; then
  info "Creating virtual environment..."
  python3 -m venv venv
fi
source venv/bin/activate

# ── Dependencies ──────────────────────────────────────────────
info "Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet django>=4.2

# ── Database ──────────────────────────────────────────────────
info "Applying migrations..."
python manage.py migrate --run-syncdb 2>/dev/null || python manage.py migrate

# ── Seed data ─────────────────────────────────────────────────
info "Loading seed data (typologies, modules, scenarios, questions)..."
python manage.py seed_data 2>/dev/null || warn "Seed data already loaded or command not found."

# ── Admin account ─────────────────────────────────────────────
info "Setting up admin account..."
echo ""
echo "  The admin email is: carlos.nyaruwata@outlook.com"
echo "  You can set the password two ways:"
echo ""
echo "  1) Direct (no email needed):"
echo "     python manage.py create_admin --password 'YourPassword123'"
echo ""
echo "  2) Via email invitation (requires SMTP config in settings.py):"
echo "     python manage.py create_admin --send-email"
echo ""

# Auto-create admin token and show URL
python manage.py create_admin 2>&1

echo ""
info "═══════════════════════════════════════════════"
info "  Starting PhishSIM at http://127.0.0.1:8000"
info "═══════════════════════════════════════════════"
echo ""
python manage.py runserver 127.0.0.1:8000
