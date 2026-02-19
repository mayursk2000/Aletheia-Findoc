# Fix: ModuleNotFoundError: No module named 'django'

## Problem
You're getting this error because Django is not accessible. This usually means:
1. Virtual environment is not activated, OR
2. Dependencies are not installed in the virtual environment

## ✅ Step-by-Step Solution

### Step 1: Open PowerShell or Command Prompt
Navigate to your project directory:
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
```

### Step 2: Activate Virtual Environment

**Option A: PowerShell (Recommended for Windows)**
```powershell
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Option B: Command Prompt (CMD)**
```cmd
venv\Scripts\activate
```

**Option C: Using Python directly**
```powershell
.\venv\Scripts\python.exe manage.py runserver
```

### Step 3: Verify Virtual Environment is Activated

You should see `(venv)` at the beginning of your terminal prompt:
```
(venv) PS C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia>
```

If you DON'T see `(venv)`, the activation didn't work. Try Step 2 again.

### Step 4: Check if Django is Installed

```powershell
python -m pip list | Select-String django
```

If Django is NOT listed, proceed to Step 5.

### Step 5: Install Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- Django>=5.2.3
- celery
- redis
- And all other dependencies

**Wait for installation to complete** (this may take a few minutes).

### Step 6: Verify Django Installation

```powershell
python -c "import django; print(django.get_version())"
```

You should see a version number like `5.2.3`

### Step 7: Test Django

```powershell
python manage.py --version
```

Should output: `5.2.3` or similar

### Step 8: Run the Server

```powershell
python manage.py runserver
```

Should now work! ✅

---

## 🔍 Quick Diagnosis Commands

Run these to diagnose the issue:

```powershell
# Check current Python location
python --version
where python

# Check if venv is activated (should show venv path)
python -c "import sys; print(sys.executable)"

# Check installed packages
pip list
```

---

## ⚠️ Common Issues & Fixes

### Issue 1: Execution Policy Error in PowerShell

**Error:**
```
cannot be loaded because running scripts is disabled on this system
```

**Fix:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try activating again.

---

### Issue 2: Wrong Python Interpreter

**Problem:** Using system Python instead of venv Python

**Fix:**
- Make sure `(venv)` appears in prompt
- Or use full path: `.\venv\Scripts\python.exe manage.py runserver`

---

### Issue 3: Dependencies Not Installing

**Problem:** pip install fails

**Fix:**
```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Install one by one if needed
pip install Django>=5.2.3
pip install celery
pip install redis
# etc...
```

---

### Issue 4: Virtual Environment Corrupted

**Problem:** venv exists but doesn't work

**Fix:** Recreate virtual environment
```powershell
# Delete old venv
Remove-Item -Recurse -Force venv

# Create new venv
python -m venv venv

# Activate
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

---

## 🎯 Complete Quick Fix Script

Copy and paste this entire block into PowerShell:

```powershell
# Navigate to project
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia

# Set execution policy (if needed)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Verify activation
python -c "import sys; print('Python path:', sys.executable)"

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Verify Django
python -c "import django; print('Django version:', django.get_version())"

# Test Django
python manage.py --version

# If all above works, run server
python manage.py runserver
```

---

## ✅ Success Indicators

You'll know it's working when:

1. ✅ `(venv)` appears in your prompt
2. ✅ `python -c "import django; print(django.get_version())"` shows a version
3. ✅ `python manage.py runserver` starts the server
4. ✅ You see: "Starting development server at http://127.0.0.1:8000/"

---

## 📝 Remember

**Every time you open a new terminal** to work on this project:

1. Navigate to project directory
2. **Activate virtual environment** ← This is crucial!
3. Then run your commands

You MUST activate the virtual environment in every new terminal window!

---

## 🆘 Still Having Issues?

1. Check Python version: `python --version` (should be 3.8+)
2. Verify you're in the right directory
3. Try recreating the virtual environment
4. Check for any error messages during pip install


