# Fix: Virtual Environment Not Activating - Text File Opens Instead

## Problem
When you run the activation command, a text file opens instead of activating the virtual environment, and `(venv)` doesn't show in the prompt.

## ✅ Solutions (Try in Order)

### Solution 1: Use Command Prompt (CMD) Instead of PowerShell

**Step 1:** Open **Command Prompt** (not PowerShell)
- Press `Win + R`
- Type `cmd` and press Enter

**Step 2:** Navigate to project
```cmd
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
```

**Step 3:** Activate using .bat file
```cmd
venv\Scripts\activate.bat
```

**You should see:**
```
(venv) C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia>
```

---

### Solution 2: Fix PowerShell Execution Policy

**In PowerShell (Run as Administrator):**

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try activating again:
```powershell
.\venv\Scripts\Activate.ps1
```

---

### Solution 3: Use Direct Python Path (No Activation Needed)

You can skip activation and use the full path to Python in the venv:

**PowerShell or CMD:**
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\python.exe manage.py runserver
```

Or for any command:
```powershell
.\venv\Scripts\python.exe <command>
```

Example:
```powershell
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py createsuperuser
```

---

### Solution 4: Create a Batch File Helper

Create a file called `activate-venv.bat` in your project root:

```batch
@echo off
call venv\Scripts\activate.bat
cmd /k
```

Then just double-click this file, and it will open a Command Prompt with venv activated.

---

### Solution 5: Use Python's Built-in Activation

```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
python -m venv --clear venv  # Only if venv is broken
```

Then try activation again.

---

## 🎯 Recommended Approach: Use Command Prompt (CMD)

**For Windows, CMD is often more reliable:**

1. Open **Command Prompt** (Win + R → `cmd`)
2. Navigate: `cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia`
3. Activate: `venv\Scripts\activate.bat`
4. Verify: You should see `(venv)` in prompt
5. Run commands: `python manage.py runserver`

---

## 🔍 Verify Virtual Environment is Working

After activation (or using direct path), verify:

```cmd
python --version
python -c "import sys; print(sys.executable)"
```

**Should show:**
- Python version
- Path containing `...\Aletheia\venv\...`

If it shows a different path (like `C:\Python39\...`), the venv is NOT active.

---

## 📝 Quick Reference

### Using CMD (Recommended)
```cmd
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
venv\Scripts\activate.bat
python manage.py runserver
```

### Using PowerShell (After fixing policy)
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

### Using Direct Path (No activation needed)
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\python.exe manage.py runserver
```

---

## ✅ Test It

Try this command (works without activation):
```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\python.exe -c "import django; print('Django works!')"
```

If this works, Django is properly installed. You can use this method (direct path) instead of activation.


