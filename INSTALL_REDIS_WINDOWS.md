# 🔧 Install Redis on Windows

## Current Situation
Redis is not installed or not accessible. Celery needs Redis to work.

---

## ✅ Solution Options

### Option 1: Install Redis via WSL (Recommended for Windows)

**Step 1:** Install WSL (if not already installed)
```powershell
wsl --install
```

**Step 2:** Restart your computer

**Step 3:** Open WSL terminal and install Redis
```bash
wsl
sudo apt update
sudo apt install redis-server
```

**Step 4:** Start Redis in WSL
```bash
redis-server
```

**Keep WSL terminal open!**

---

### Option 2: Use Docker (Easiest)

**Step 1:** Install Docker Desktop
- Download: https://www.docker.com/products/docker-desktop/
- Install and restart computer

**Step 2:** Start Docker Desktop

**Step 3:** Run Redis container
```powershell
docker run -d -p 6379:6379 --name redis redis:latest
```

**Step 4:** Verify it's running
```powershell
docker ps
```

**Redis will start automatically when Docker starts!**

To stop Redis:
```powershell
docker stop redis
```

To start Redis again:
```powershell
docker start redis
```

---

### Option 3: Download Redis for Windows (Native)

**Step 1:** Download Redis
- Go to: https://github.com/microsoftarchive/redis/releases
- Download: `Redis-x64-3.0.504.msi` (or latest)

**Step 2:** Install Redis
- Run the installer
- Follow installation wizard
- Choose "Add to PATH" during installation

**Step 3:** Start Redis
```powershell
redis-server
```

Or start as Windows service:
```powershell
# PowerShell as Administrator
Start-Service Redis
```

---

### Option 4: Use Memurai (Redis Alternative for Windows)

**Step 1:** Download Memurai
- Go to: https://www.memurai.com/get-memurai
- Download and install

**Step 2:** Memurai runs as a Windows service automatically

**Step 3:** Test connection
```powershell
memurai-cli ping
```

---

## 🚀 Quick Start (Docker Method - Easiest)

If you have Docker installed:

### One-time setup:
```powershell
docker run -d -p 6379:6379 --name redis redis:latest
```

### Start Redis (every time you restart computer):
```powershell
docker start redis
```

### Stop Redis:
```powershell
docker stop redis
```

### Check if Redis is running:
```powershell
docker ps
```

Should show redis container in the list.

---

## ✅ Verify Redis is Working

After installing and starting Redis, test it:

### If using WSL:
```bash
wsl
redis-cli ping
```

### If using Docker:
```powershell
docker exec -it redis redis-cli ping
```

### If using native Windows Redis:
```powershell
redis-cli ping
```

**Should return:** `PONG`

---

## 🎯 Recommended Setup for Windows

**Best option: Docker**

**Why:**
- ✅ Easy to install and manage
- ✅ Starts automatically
- ✅ No complex Windows service configuration
- ✅ Works reliably on Windows

**Commands:**
```powershell
# Install Docker Desktop first, then:
docker run -d -p 6379:6379 --name redis redis:latest

# Verify
docker ps

# Test
docker exec -it redis redis-cli ping
# Should return: PONG
```

---

## 📋 After Redis is Running

Once Redis is running, you can:

1. **Start Celery Worker** (Terminal 2):
   ```powershell
   cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
   .\venv\Scripts\python.exe -m celery -A fundapp worker --loglevel=info
   ```

2. **Start Django Server** (Terminal 3):
   ```powershell
   .\venv\Scripts\python.exe manage.py runserver
   ```

---

## 🔍 Check if Redis is Accessible

Test from Python:

```powershell
.\venv\Scripts\python.exe -c "import redis; r = redis.Redis(); print('PONG' if r.ping() else 'FAILED')"
```

Should print: `PONG`

---

## ⚠️ Common Issues

### Issue: Docker not installed
**Solution:** Install Docker Desktop or use WSL method

### Issue: Port 6379 already in use
**Solution:** 
- Find what's using it: `netstat -ano | findstr :6379`
- Stop the service or use different port

### Issue: WSL not installed
**Solution:** 
- Run: `wsl --install`
- Restart computer
- Then install Redis in WSL

---

## 📝 Summary

1. **Choose installation method** (Docker recommended)
2. **Install and start Redis**
3. **Verify:** Should respond to `ping` with `PONG`
4. **Start Celery worker** (it should now connect)
5. **Start Django server**

**All three (Redis, Celery, Django) must be running!**


