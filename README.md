# PhishSIM — Phishing Simulation & Awareness Platform
**Carlos Nyaruwata R223703H | Catholic University of Zimbabwe**

A web-based platform for phishing simulation, fraud awareness training, and user performance tracking.

---

## Quick Start (One Command)

```bash
cd phishsim_enhanced
bash setup.sh
```

Then open **http://127.0.0.1:8000** in your browser.

---

## Admin Account Setup

The admin is **carlos.nyaruwata@outlook.com** (`username: carlos_admin`).

### Option A — Set password directly (fastest):
```bash
python manage.py create_admin --password "YourPassword123"
```

### Option B — Email invitation (SMTP required):
1. Edit `phishsim_project/settings.py`, set `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`
   (or set env vars `PHISHSIM_EMAIL_USER` / `PHISHSIM_EMAIL_PASSWORD`)
2. Run:
   ```bash
   python manage.py create_admin --send-email
   ```
3. Carlos clicks the link in the email → sets password → logs in as admin

### Option C — Via the web UI:
Visit `http://127.0.0.1:8000/admin-setup/` while logged in as any staff user.

---

## Manual Setup

```bash
# 1. Create and activate venv
python3 -m venv venv && source venv/bin/activate

# 2. Install dependencies
pip install django>=4.2

# 3. Apply migrations
python manage.py migrate

# 4. Load seed data
python manage.py seed_data

# 5. Create admin account
python manage.py create_admin --password "Admin1234!"

# 6. Run server
python manage.py runserver
```

---

## Email Configuration (Gmail)

Edit `phishsim_project/settings.py` or set environment variables:

```bash
export PHISHSIM_EMAIL_USER="your_gmail@gmail.com"
export PHISHSIM_EMAIL_PASSWORD="your_app_password"
```

> **Note:** Use a Gmail App Password (not your login password).
> Go to Google Account → Security → 2FA → App passwords.

---

## Features & URLs

| Feature | URL | Access |
|---------|-----|--------|
| Home | / | Public |
| Register | /register/ | Public |
| Login | /login/ | Public |
| Contact | /contact/ | Public |
| Admin Setup | /admin-setup/ | Staff |
| Set Admin Password | /admin-setup/set-password/`<token>`/ | Via email link |
| Dashboard | /dashboard/ | Authenticated |
| Pre-Assessment | /assessment/pre/ | Authenticated |
| Post-Assessment | /assessment/post/ | Authenticated |
| Educational Modules | /modules/ | Authenticated |
| Simulations | /simulations/ | Authenticated |
| Performance | /performance/ | Authenticated |
| Certificate | /certificate/ | Authenticated |
| Admin Analytics | /analytics/ | Staff only |
| Admin Inbox | /inbox/ | Staff only |
| Leaderboard API | /api/leaderboard/ | Authenticated |
| Django Admin | /admin/ | Superuser |

---

## Tech Stack
- **Backend:** Python 3.11+, Django 4.2+
- **Database:** SQLite (dev)
- **Frontend:** HTML5, Bootstrap 5, Bootstrap Icons
- **Email:** Django SMTP (Gmail compatible)
- **Architecture:** MVT (Model-View-Template)

---

## Fraud Typologies Covered
1. Phishing
2. Fake Websites & Domain Spoofing
3. Social Engineering
4. Identity Theft
5. Online Payment Fraud & Account Takeover
