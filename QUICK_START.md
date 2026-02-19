# ⚡ Aletheia - Quick Start Cheat Sheet

## 🎯 One-Page Quick Reference

### First Time Setup (Do Once)

```bash
# 1. Navigate to project
cd Aletheia

# 2. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
# source venv/bin/activate    # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment variables
copy env.example .env
# Edit .env and add ANTHROPIC_API_KEY

# 5. Setup database
python manage.py migrate
python manage.py createsuperuser  # Optional
python manage.py collectstatic
```

---

### Daily Startup (3 Terminal Windows)

```
┌─────────────────────────────────────────────────────────┐
│  TERMINAL 1: Redis Server                               │
├─────────────────────────────────────────────────────────┤
│  redis-server                                           │
│                                                         │
│  ✅ Should see: "Ready to accept connections"          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  TERMINAL 2: Celery Worker                              │
├─────────────────────────────────────────────────────────┤
│  cd Aletheia                                            │
│  .\venv\Scripts\Activate.ps1                           │
│  celery -A fundapp worker --loglevel=info              │
│                                                         │
│  ✅ Should see: "celery@hostname ready."               │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  TERMINAL 3: Django Server                              │
├─────────────────────────────────────────────────────────┤
│  cd Aletheia                                            │
│  .\venv\Scripts\Activate.ps1                           │
│  python manage.py runserver                             │
│                                                         │
│  ✅ Should see: "Starting development server at..."    │
└─────────────────────────────────────────────────────────┘
```

---

### Access Points

| Service | URL | Credentials |
|---------|-----|-------------|
| **App** | http://127.0.0.1:8000/ | Your user account |
| **Admin** | http://127.0.0.1:8000/admin/ | Superuser |

---

### Common Commands

```bash
# Activate venv
.\venv\Scripts\Activate.ps1        # Windows PowerShell
venv\Scripts\activate              # Windows CMD
source venv/bin/activate           # Mac/Linux

# Django
python manage.py runserver         # Start server
python manage.py migrate           # Run migrations
python manage.py createsuperuser   # Create admin
python manage.py collectstatic     # Collect static files

# Celery
celery -A fundapp worker --loglevel=info    # Start worker
celery -A fundapp inspect active            # Check active tasks

# Redis
redis-cli ping                     # Check if running
redis-cli                          # Connect to Redis CLI
```

---

### Health Checks

✅ **Redis Running?**
```bash
redis-cli ping
# Should return: PONG
```

✅ **Celery Connected?**
Look for in Terminal 2:
```
Connected to redis://localhost:6379/0
celery@hostname ready.
```

✅ **Django Running?**
Open browser: http://127.0.0.1:8000/
Should see the homepage.

---

### Troubleshooting Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| Redis connection error | Start Redis: `redis-server` |
| Celery not found | Activate venv, reinstall: `pip install celery` |
| Port 8000 in use | Use different port: `runserver 8001` |
| Migration errors | Run: `python manage.py migrate` |
| API key error | Check `.env` file has `ANTHROPIC_API_KEY` |

---

### Stopping Everything

Press `Ctrl+C` in each terminal (in reverse order):
1. Terminal 3 (Django)
2. Terminal 2 (Celery)
3. Terminal 1 (Redis)

---

📖 **For detailed instructions, see `RUNNING_GUIDE.md`**



