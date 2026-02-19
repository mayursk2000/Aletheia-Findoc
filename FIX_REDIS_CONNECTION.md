# 🔴 Fix: Redis Connection Error

## Problem
Celery worker cannot connect to Redis. Error:
```
Error 10061 connecting to localhost:6379. 
No connection could be made because the target machine actively refused it.
```

**This means Redis server is NOT running.**

---

## ✅ Solution: Start Redis Server

You need to start Redis **before** starting the Celery worker.

---

## 🚀 Step-by-Step Fix

### Step 1: Check if Redis is Running

Open a **new terminal** and run:
```powershell
redis-cli ping
```

**If Redis is running:**
- Should return: `PONG`

**If Redis is NOT running:**
- You'll get a connection error
- Proceed to Step 2

---

### Step 2: Start Redis Server

Choose the method that applies to your setup:

#### Option A: Redis Installed Natively (Windows)

**Open a NEW terminal window** (Terminal 1):

```powershell
redis-server
```

You should see:
```
[timestamp] Redis server vX.X.X started
[timestamp] * Ready to accept connections
```

**Keep this terminal window open!**

---

#### Option B: Redis via Docker

**Open a NEW terminal:**

```powershell
docker run -d -p 6379:6379 redis:latest
```

**Check if container is running:**
```powershell
docker ps
```

---

#### Option C: Redis via WSL (Windows Subsystem for Linux)

**Open WSL terminal:**

```bash
wsl
redis-server
```

**Keep this terminal window open!**

---

#### Option D: Redis as Windows Service

If Redis is installed as a service:

**Start the service:**
```powershell
# PowerShell (as Administrator)
Start-Service Redis

# Or use Services app:
# Win + R → services.msc → Find "Redis" → Start
```

---

### Step 3: Verify Redis is Running

**In a new terminal:**

```powershell
redis-cli ping
```

**Should return:** `PONG`

If you get `PONG`, Redis is working! ✅

---

### Step 4: Start Celery Worker (Terminal 2)

**Once Redis is running**, go back to your Celery worker terminal and it should automatically connect.

If it doesn't connect automatically:
1. **Stop Celery** (Ctrl+C in the Celery terminal)
2. **Start it again:**
   ```powershell
   cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
   .\venv\Scripts\python.exe -m celery -A fundapp worker --loglevel=info
   ```

**You should now see:**
```
[2025-12-12 XX:XX:XX,XXX: INFO/MainProcess] Connected to redis://localhost:6379/0
[2025-12-12 XX:XX:XX,XXX: INFO/MainProcess] celery@hostname ready.
```

---

## 📋 Complete Setup (3 Terminals)

You need **3 terminal windows** running:

### Terminal 1: Redis Server
```powershell
redis-server
```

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

**All three must be running simultaneously!**

---

## 🔍 Troubleshooting

### Issue: `redis-server` command not found

**Problem:** Redis is not installed or not in PATH.

**Solution:**
1. Install Redis for Windows:
   - Download from: https://github.com/microsoftarchive/redis/releases
   - Or use Docker: `docker pull redis`
   - Or use WSL

2. Check if Redis is installed:
   ```powershell
   where redis-server
   ```

---

### Issue: Port 6379 is already in use

**Problem:** Another service is using port 6379.

**Solution:**
1. Find what's using the port:
   ```powershell
   netstat -ano | findstr :6379
   ```

2. Kill the process or use a different Redis port (requires config change)

---

### Issue: Redis starts but Celery still can't connect

**Check Redis is listening:**
```powershell
redis-cli -h localhost -p 6379 ping
```

**Check firewall:**
- Make sure Windows Firewall isn't blocking Redis
- Try temporarily disabling firewall to test

---

### Issue: Redis connection works but tasks fail

**Check Celery config:**
- Make sure `CELERY_BROKER_URL` in `settings.py` matches your Redis setup
- Default: `redis://localhost:6379/0`

---

## ✅ Success Indicators

**Redis is working when:**
```powershell
redis-cli ping
# Returns: PONG
```

**Celery is connected when you see:**
```
[INFO/MainProcess] Connected to redis://localhost:6379/0
[INFO/MainProcess] celery@hostname ready.
```

**NOT these errors:**
```
❌ Error 10061 connecting to localhost:6379
❌ Connection refused
❌ Trying again in 2.00 seconds...
```

---

## 🎯 Quick Check Script

Create a file `check-redis.py`:

```python
import redis
import sys

try:
    r = redis.Redis(host='localhost', port=6379, db=0)
    response = r.ping()
    if response:
        print("✓ Redis is running and accessible!")
        sys.exit(0)
    else:
        print("✗ Redis is not responding")
        sys.exit(1)
except redis.ConnectionError:
    print("✗ Cannot connect to Redis. Is Redis running?")
    print("\nStart Redis with:")
    print("  redis-server")
    sys.exit(1)
```

Run it:
```powershell
.\venv\Scripts\python.exe check-redis.py
```

---

## 📝 Summary

1. **Redis must be running BEFORE Celery worker starts**
2. **Check Redis:** `redis-cli ping` (should return PONG)
3. **Start Redis:** `redis-server` (keep terminal open)
4. **Then start Celery worker**
5. **Then start Django server**

**All three services must run simultaneously!**


