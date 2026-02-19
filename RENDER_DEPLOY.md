# Deploy Aletheia to Render – Step-by-Step Guide

This guide walks you through deploying the Aletheia Django app (with Celery and Redis) on [Render](https://render.com). You need a Render account and your code in GitHub (e.g. [Aletheia-Findoc](https://github.com/mayursk2000/Aletheia-Findoc)).

---

## Overview of What You’ll Create on Render

| Service | Type | Purpose |
|--------|------|---------|
| **Web Service** | Python (Django) | Serves the app at `https://your-app.onrender.com` |
| **Background Worker** | Python (Celery) | Runs PDF extraction and other async tasks |
| **Redis** | Redis | Message broker for Celery (required) |
| **PostgreSQL** (optional) | PostgreSQL | Persistent database (recommended; otherwise SQLite resets on each deploy) |

---

## Part 1: Create a Redis Instance

1. Log in at [dashboard.render.com](https://dashboard.render.com).
2. Click **New +** → **Redis**.
3. Set:
   - **Name:** e.g. `aletheia-redis`
   - **Region:** Choose closest to you.
   - **Plan:** Free (or paid if you prefer).
4. Click **Create Redis**.
5. After it’s created, open the Redis instance and copy the **Internal Connection URL** (e.g. `rediss://red-xxx:6379`). You’ll use this as `REDIS_URL` for both the Web Service and the Background Worker.

---

## Part 2: Create a PostgreSQL Database (Recommended)

1. In the dashboard, click **New +** → **PostgreSQL**.
2. Set:
   - **Name:** e.g. `aletheia-db`
   - **Database:** e.g. `aletheia`
   - **User:** e.g. `aletheia`
   - **Region:** Same as Redis (or your preference).
   - **Plan:** Free.
3. Click **Create Database**.
4. When it’s ready, open the database and copy the **Internal Database URL** (starts with `postgresql://`). You’ll add this as `DATABASE_URL` on the Web Service.

If you skip PostgreSQL, the app will use SQLite; the file is ephemeral on Render, so data will be lost on each new deploy.

---

## Part 3: Create the Web Service (Django)

1. Click **New +** → **Web Service**.
2. **Connect repository:**  
   - Connect your GitHub account if needed.  
   - Select the repo that contains Aletheia (e.g. `mayursk2000/Aletheia-Findoc`).
3. Configure the service:
   - **Name:** e.g. `aletheia` (this will be part of your URL: `aletheia.onrender.com`).
   - **Region:** Same as Redis/PostgreSQL.
   - **Branch:** `main` (or your default branch).
   - **Runtime:** **Python 3**.
   - **Build Command:** (use either)
     ```bash
     pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
     ```
     Or: `./build.sh` (if your repo has the `build.sh` script).
   - **Start Command:**
     ```bash
     gunicorn fundapp.wsgi:application
     ```
4. **Instance type:** Free (or paid).
5. Click **Advanced** and add **Environment Variables** (see table below). Add every variable from the table; use **Generate** for `SECRET_KEY` and paste the Redis and database URLs where indicated.

### Environment variables for the Web Service

| Key | Value | Notes |
|-----|--------|--------|
| `SECRET_KEY` | (click **Generate**) | Required for Django. |
| `DEBUG` | `False` | Keep `False` in production. |
| `DATABASE_URL` | *(Internal Database URL from PostgreSQL)* | Only if you created PostgreSQL. |
| `REDIS_URL` | *(Internal Connection URL from Redis)* | Required for Celery. |
| `ANTHROPIC_API_KEY` | Your Anthropic API key | Required for PDF extraction. |
| `ALLOWED_HOSTS` | `.onrender.com` | Or leave blank; app can use `RENDER_EXTERNAL_HOSTNAME` automatically. |

You can add more later (e.g. `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`) if you use email.

6. Click **Create Web Service**. Render will build and deploy. The first deploy may take a few minutes.
7. When it’s live, open **Logs** and fix any errors (e.g. missing env var). Your app URL will be like: `https://aletheia.onrender.com`.

---

## Part 4: Create the Background Worker (Celery)

1. Click **New +** → **Background Worker**.
2. Select the **same repository** and **same branch** as the Web Service.
3. Configure:
   - **Name:** e.g. `aletheia-celery`.
   - **Region:** Same as Web Service.
   - **Runtime:** **Python 3**.
   - **Build Command:**
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     celery -A fundapp worker --loglevel=info
     ```
4. **Instance type:** Free (or same as your plan).
5. In **Environment**, add the **same environment variables** as the Web Service, at least:
   - `SECRET_KEY` (same value as Web Service).
   - `REDIS_URL` (same Redis Internal URL).
   - `DATABASE_URL` (same as Web Service, if you use PostgreSQL).
   - `ANTHROPIC_API_KEY` (same as Web Service).
   - `DEBUG` = `False`.

You can use **Environment Groups** in Render to share variables between Web Service and Worker so you don’t duplicate them.

6. Click **Create Background Worker**. After the first deploy, Celery will connect to Redis and process tasks triggered by the Django app.

---

## Part 5: Create an Admin User (After First Deploy)

1. In the Render dashboard, open your **Web Service** (Django).
2. Open the **Shell** tab (or **Shell** from the service menu).
3. In the shell, run:
   ```bash
   python manage.py createsuperuser
   ```
4. Enter username, email, and password when prompted.
5. Visit `https://your-app.onrender.com/admin/` and log in with that superuser.

---

## Part 6: Optional – Custom Domain and HTTPS

- In your Web Service → **Settings** → **Custom Domains**, add your domain and follow Render’s DNS instructions.
- If you add a custom domain, set `ALLOWED_HOSTS` in the Web Service env to include it, e.g. `yourdomain.com,.onrender.com`, or rely on the app’s logic that uses `RENDER_EXTERNAL_HOSTNAME` (see `settings.py`).

---

## Quick Reference: Build and Start Commands

| Service | Build Command | Start Command |
|---------|----------------|----------------|
| **Web Service** | `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` | `gunicorn fundapp.wsgi:application` |
| **Background Worker** | `pip install -r requirements.txt` | `celery -A fundapp worker --loglevel=info` |

---

## Troubleshooting

- **Build fails:** Check the **Logs** tab. Common issues: wrong Python version (set in Render or use a `runtime.txt`), missing dependency in `requirements.txt`, or typo in build command.
- **Application error / 500:** Check Web Service **Logs**. Often caused by missing `SECRET_KEY`, `DATABASE_URL`, or `REDIS_URL`; fix in **Environment** and redeploy.
- **Celery not processing tasks:** Ensure the Background Worker has the same `REDIS_URL` as the Web Service and that Redis is running. Check Worker **Logs** for connection errors.
- **Static files missing:** The project uses WhiteNoise; `collectstatic` must run in the build command. If you changed static config, redeploy after updating the build command.
- **Database errors:** If using PostgreSQL, ensure `DATABASE_URL` is the **Internal** URL and that both Web Service and Worker use the same value.

---

## Deploying Updates

After you push to the connected branch on GitHub, Render will automatically redeploy both the Web Service and the Background Worker (if they use the same repo/branch). You can also trigger a **Manual Deploy** from the dashboard.

---

For more detail, see [Render’s Django guide](https://render.com/docs/deploy-django) and [Environment variables](https://render.com/docs/configure-environment-variables).
