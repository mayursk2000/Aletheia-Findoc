"""
Quick script to create a test superuser for Aletheia
Run this to create a user with username 'admin' and password 'admin123'
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fundapp.settings')
django.setup()

from django.contrib.auth.models import User

# Credentials
username = 'admin'
email = 'admin@example.com'
password = 'admin123'

# Check if user exists
if User.objects.filter(username=username).exists():
    user = User.objects.get(username=username)
    user.set_password(password)
    user.is_superuser = True
    user.is_staff = True
    user.save()
    print(f"User '{username}' already existed - password updated!")
else:
    User.objects.create_superuser(username=username, email=email, password=password)
    print(f"Superuser '{username}' created successfully!")

print(f"\n{'='*50}")
print(f"LOGIN CREDENTIALS:")
print(f"{'='*50}")
print(f"Username: {username}")
print(f"Password: {password}")
print(f"{'='*50}")
print(f"\nLogin at: http://127.0.0.1:8000/login/")
print(f"Admin at: http://127.0.0.1:8000/admin/")

