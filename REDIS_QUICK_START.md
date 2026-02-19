# 🚀 Redis Quick Start Guide

## ✅ Redis is Now Running!

Redis has been started using Docker and is ready to use.

---

## 🎯 Quick Commands

### Start Redis (if stopped)
**Double-click:** `start-redis.bat`

**Or manually:**
```powershell
docker start redis
```

### Stop Redis
**Double-click:** `stop-redis.bat`

**Or manually:**
```powershell
docker stop redis
```

### Check if Redis is Running
```powershell
docker exec redis redis-cli ping
```

**Should return:** `PONG`

---

## 📋 Complete Application Startup

### Terminal 1: Redis (Docker)
```powershell
docker start redis
```
*(Or double-click `start-redis.bat`)*

### Terminal 2: Celery Worker
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\python.exe -m celery -A fundapp worker --loglevel=info
```

### Terminal 3: Django Server
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\python.exe manage.py runserver
```

---

## ✅ Verify Everything is Working

### Check Redis
```powershell
docker exec redis redis-cli ping
# Should return: PONG
```

### Check Celery Connection
Look for this in Celery terminal:
```
[INFO/MainProcess] Connected to redis://localhost:6379/0
```

### Check Django
Open browser: http://127.0.0.1:8000/

---

## 🔄 Daily Usage

**Every time you restart your computer:**

1. Start Redis: `docker start redis` or double-click `start-redis.bat`
2. Start Celery worker
3. Start Django server

**Redis will keep running until you stop it!**

---

## 🛑 Stop Everything

1. Stop Django: `Ctrl+C` in Django terminal
2. Stop Celery: `Ctrl+C` in Celery terminal  
3. Stop Redis: `docker stop redis` or double-click `stop-redis.bat`

---

## 📝 Notes

- Redis container name: `redis`
- Redis port: `6379`
- Redis runs in background (daemon mode)
- Container persists between restarts (just need to start it)

**Redis is ready! Your Celery worker should connect now.** ✅


