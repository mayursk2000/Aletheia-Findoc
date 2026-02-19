# 🔐 Create Login Credentials for Aletheia

## Current Status
**No users exist in the database.** You need to create a superuser account to log in.

---

## ✅ Step 1: Create Superuser Account

### Using Direct Python Path (Recommended)

Open PowerShell or Command Prompt and run:

```powershell
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
.\venv\Scripts\python.exe manage.py createsuperuser
```

### Using Command Prompt with Activation

```cmd
cd C:\Users\mayur\OneDrive\Desktop\Desktop\Aletheia
venv\Scripts\activate.bat
python manage.py createsuperuser
```

---

## 📝 Step 2: Enter Details

When you run the command, you'll be prompted for:

1. **Username:** (Enter any username you want)
   - Example: `admin` or `yourname`

2. **Email address:** (Optional, press Enter to skip)
   - Example: `admin@example.com` or leave blank

3. **Password:** (Enter a password)
   - **Important:** Password won't show as you type (it's hidden)
   - Example: `admin123` or something more secure

4. **Password (again):** (Confirm the password)

**Example session:**
```
Username (leave blank to use 'computer-name'): admin
Email address: admin@example.com
Password: 
Password (again): 
Superuser created successfully.
```

---

## 🎯 Step 3: Login Credentials

After creating the superuser, use these credentials:

### Login Page
**URL:** `http://127.0.0.1:8000/login/`

### Credentials
- **Username:** (The username you just created)
- **Password:** (The password you just created)

**Example:**
- Username: `admin`
- Password: `admin123`

---

## 🚀 Quick Setup Script

If you want to create a user with a simple password for testing, you can use this Python script:

Create a file called `create-user.py`:

```python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fundapp.settings')
django.setup()

from django.contrib.auth.models import User

# Create superuser
username = 'admin'
email = 'admin@example.com'
password = 'admin123'

if User.objects.filter(username=username).exists():
    print(f"User '{username}' already exists!")
else:
    User.objects.create_superuser(username=username, email=email, password=password)
    print(f"Superuser '{username}' created successfully!")
    print(f"Username: {username}")
    print(f"Password: {password}")
```

Then run:
```powershell
.\venv\Scripts\python.exe create-user.py
```

**⚠️ Note:** This creates a user with a simple password - **only use this for development/testing!**

---

## 🔍 Check Existing Users

To see all users in the database:

```powershell
.\venv\Scripts\python.exe manage.py shell -c "from django.contrib.auth.models import User; [print(f'{u.username} - Superuser: {u.is_superuser}') for u in User.objects.all()]"
```

---

## 🎯 Login URLs

After creating credentials, you can log in at:

- **Main Login:** http://127.0.0.1:8000/login/
- **Django Admin:** http://127.0.0.1:8000/admin/
  - (Uses same credentials)

---

## 📋 Summary

1. **Create superuser:**
   ```powershell
   .\venv\Scripts\python.exe manage.py createsuperuser
   ```

2. **Enter username and password when prompted**

3. **Login at:** http://127.0.0.1:8000/login/
   - Use the username and password you just created

---

## 🔐 Default Test Credentials (Quick Setup)

If you want to quickly create a test user, I can create a script for you. Just let me know!

**Suggested test credentials:**
- Username: `admin`
- Password: `admin123`

*(Remember to change these in production!)*


