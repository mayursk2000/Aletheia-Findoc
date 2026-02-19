# Aletheia - Quick Start Guide

## 🚀 Steps to Run the Application

This guide will walk you through running Aletheia step by step.

---

## Prerequisites Checklist

Before starting, ensure you have:
- [ ] Python 3.8+ installed
- [ ] Redis Server installed and running
- [ ] Anthropic API key (for PDF extraction)

---

## Step-by-Step Setup

### Step 1: Navigate to Project Directory

```bash
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
```

Or if you're cloning fresh:
```bash
git clone <repository-url>
cd Aletheia
```

---

### Step 2: Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
```

**macOS/Linux:**
```bash
python3 -m venv venv
```

---

### Step 3: Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

✅ **You should see `(venv)` in your terminal prompt when activated.**

---

### Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**If you encounter issues with `fitz`, install separately:**
```bash
pip install PyMuPDF
```

---

### Step 5: Create Environment Variables File

**Windows (PowerShell):**
```powershell
Copy-Item env.example .env
```

**Windows (Command Prompt):**
```cmd
copy env.example .env
```

**macOS/Linux:**
```bash
cp env.example .env
```

---

### Step 6: Configure Environment Variables

Open the `.env` file in a text editor and update:

**Required:**
```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

**Optional (has defaults):**
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
```

**Optional (for email notifications):**
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com
```

**🔑 Getting Anthropic API Key:**
1. Visit https://console.anthropic.com/
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy and paste into `.env` file

**🔑 Generate Django Secret Key (optional):**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

### Step 7: Run Database Migrations

```bash
python manage.py migrate
```

This creates the database tables.

---

### Step 8: Create Superuser (Optional but Recommended)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account. You'll need:
- Username
- Email (optional)
- Password

---

### Step 9: Collect Static Files

```bash
python manage.py collectstatic
```

Press `yes` when prompted.

---

## 🏃 Running the Application

The application requires **THREE separate terminal windows** running simultaneously.

---

### Terminal 1: Start Redis Server

Open a **new terminal window** and:

**Windows (if installed natively):**
```cmd
redis-server
```

**Windows (using Docker):**
```powershell
docker run -d -p 6379:6379 redis:latest
```

**Windows (using WSL):**
```bash
wsl
redis-server
```

**macOS:**
```bash
brew services start redis
# OR
redis-server
```

**Linux:**
```bash
sudo systemctl start redis
# OR
redis-server
```

**✅ Verify Redis is running:**
Open another terminal and run:
```bash
redis-cli ping
```
Should return: `PONG`

**Keep this terminal window open!**

---

### Terminal 2: Start Celery Worker

Open a **new terminal window**, navigate to project, activate venv, then:

```bash
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# OR
venv\Scripts\activate  # Windows CMD
# OR
source venv/bin/activate  # macOS/Linux
```

**Start Celery Worker:**
```bash
celery -A fundapp worker --loglevel=info
```

**You should see output like:**
```
-------------- celery@hostname v5.x.x
--- ***** ----- 
-- ******* ---- Windows-10 2024-xx-xx xx:xx:xx
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .> app:         fundapp:0x...
- ** ---------- .> transport:   redis://localhost:6379/0
- ** ---------- .> results:     redis://localhost:6379/0
- *** --- * --- .> concurrency: 1 (solo)
-- ******* ---- .> task events: OFF (enable -E to monitor tasks in this worker)
--- ***** ----- 
 -------------- [queues]
                .> celery           exchange=celery(direct) key=celery
                
[tasks]
  . funds.tasks.run_extraction_task

[2024-xx-xx xx:xx:xx,xxx: INFO/MainProcess] Connected to redis://localhost:6379/0
[2024-xx-xx xx:xx:xx,xxx: INFO/MainProcess] mingle: searching for neighbors
[2024-xx-xx xx:xx:xx,xxx: INFO/MainProcess] mingle: all alone
[2024-xx-xx xx:xx:xx,xxx: INFO/MainProcess] celery@hostname ready.
```

**Keep this terminal window open!**

---

### Terminal 3: Start Django Server

Open a **third terminal window**, navigate to project, activate venv, then:

```bash
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# OR
venv\Scripts\activate  # Windows CMD
# OR
source venv/bin/activate  # macOS/Linux
```

**Start Django Server:**
```bash
python manage.py runserver
```

**You should see:**
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
January 15, 2024 - 10:30:00
Django version 5.2.3, using settings 'fundapp.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

**🎉 Application is now running!**

---

## 🌐 Accessing the Application

Open your web browser and navigate to:

**Main Application:**
```
http://127.0.0.1:8000/
```

**Django Admin Panel:**
```
http://127.0.0.1:8000/admin/
```
(Use the superuser credentials you created in Step 8)

---

## 📝 Quick Reference: Terminal Summary

You should have **3 terminals** running:

| Terminal | Command | Status |
|----------|---------|--------|
| **Terminal 1** | `redis-server` | ✅ Running Redis |
| **Terminal 2** | `celery -A fundapp worker --loglevel=info` | ✅ Running Celery Worker |
| **Terminal 3** | `python manage.py runserver` | ✅ Running Django Server |

---

## 🧪 Testing the Application

### 1. Create a User Account

1. Go to `http://127.0.0.1:8000/`
2. Click "Login" or "Sign Up"
3. Create an account (if sign up is available) or use superuser credentials

### 2. Upload a PDF

1. Log in to the application
2. Navigate to "Upload" or "Documents" section
3. Upload a fund prospectus PDF file
4. You'll be redirected to a progress page
5. Wait for extraction to complete (30-60 seconds)
6. View the extracted fund details

### 3. View Results

- **Dashboard**: `http://127.0.0.1:8000/dashboard/`
- **Fund Summary**: `http://127.0.0.1:8000/results/`
- **Fund Details**: Click on any fund from the list

---

## 🔧 Troubleshooting

### Issue: Redis Connection Error

**Symptoms:**
```
Error: Error 111 connecting to localhost:6379. Connection refused.
```

**Solutions:**
1. Make sure Redis is running (Terminal 1)
2. Verify Redis is on port 6379:
   ```bash
   redis-cli ping
   ```
3. Check if another service is using port 6379
4. Try restarting Redis

---

### Issue: Celery Worker Not Starting

**Symptoms:**
```
Error: No module named 'celery'
```

**Solutions:**
1. Make sure virtual environment is activated
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```

**Symptoms:**
```
Error: Connection refused to redis://localhost:6379/0
```

**Solutions:**
1. Ensure Redis is running (Terminal 1)
2. Check Redis is accessible:
   ```bash
   redis-cli ping
   ```

---

### Issue: Django Server Won't Start

**Symptoms:**
```
Error: Port 8000 is already in use
```

**Solutions:**
1. Use a different port:
   ```bash
   python manage.py runserver 8001
   ```
2. Or find and kill the process using port 8000

**Symptoms:**
```
ModuleNotFoundError: No module named 'funds'
```

**Solutions:**
1. Make sure you're in the project root directory
2. Ensure virtual environment is activated
3. Check that all dependencies are installed

---

### Issue: PDF Extraction Not Working

**Symptoms:**
- Upload succeeds but extraction never completes
- Task stays in "PENDING" state

**Solutions:**
1. Check Celery worker is running (Terminal 2)
2. Check Celery worker logs for errors
3. Verify `ANTHROPIC_API_KEY` is set correctly in `.env`
4. Check Redis is running (Terminal 1)
5. Verify API key is valid at https://console.anthropic.com/

---

### Issue: Database Errors

**Symptoms:**
```
django.db.utils.OperationalError: no such table
```

**Solutions:**
1. Run migrations:
   ```bash
   python manage.py migrate
   ```

---

## 🛑 Stopping the Application

To stop the application:

1. **Terminal 3 (Django)**: Press `Ctrl+C`
2. **Terminal 2 (Celery)**: Press `Ctrl+C`
3. **Terminal 1 (Redis)**: Press `Ctrl+C` (if not running as service)

---

## 📋 Daily Usage Checklist

When starting work each day:

- [ ] Activate virtual environment
- [ ] Start Redis (Terminal 1)
- [ ] Start Celery Worker (Terminal 2)
- [ ] Start Django Server (Terminal 3)
- [ ] Verify all three are running
- [ ] Access application in browser

---

## 🔄 Restart Sequence

If you need to restart everything:

1. Stop all three terminals (Ctrl+C)
2. Start Terminal 1: `redis-server`
3. Wait 2-3 seconds
4. Start Terminal 2: `celery -A fundapp worker --loglevel=info`
5. Wait 2-3 seconds
6. Start Terminal 3: `python manage.py runserver`

---

## 🚀 Next Steps

After successfully running the application:

1. **Explore the UI**: Navigate through different pages
2. **Upload Test PDF**: Try uploading a fund prospectus
3. **View Extracted Data**: Check the fund details page
4. **Admin Panel**: Explore Django admin at `/admin/`
5. **Read Documentation**: Check `ARCHITECTURE.md` for system details

---

## 💡 Pro Tips

1. **Use separate terminal tabs** for better organization
2. **Check Celery logs** to monitor task execution
3. **Use Django admin** to manage funds and extracted fields
4. **Keep Redis running** as a service for convenience
5. **Monitor terminal outputs** for any error messages

---

## 📞 Need Help?

If you encounter issues:

1. Check the troubleshooting section above
2. Review error messages in terminal outputs
3. Verify all prerequisites are installed
4. Check `README.md` for additional information
5. Review `ARCHITECTURE.md` for system understanding

---

**Happy coding! 🎉**



