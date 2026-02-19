#!/usr/bin/env bash
# Render build script for Aletheia Django app
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
