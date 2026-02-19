# Aletheia - Fund Prospectus Extraction System

A Django-based application that extracts structured information from fund prospectus PDFs using AI-powered field extraction.

## Prerequisites

Before you begin, ensure you have the following installed on your system:

- **Python 3.8+** (Python 3.9 or higher recommended)
- **Redis Server** (required for Celery task queue)
- **Git** (for cloning the repository)

### Installing Redis

#### Windows
1. Download Redis for Windows from [here](https://github.com/microsoftarchive/redis/releases) or use WSL
2. Alternatively, use Docker: `docker run -d -p 6379:6379 redis:latest`
3. Or install via WSL (Windows Subsystem for Linux)

#### macOS
```bash
brew install redis
brew services start redis
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Aletheia
```

### 2. Create a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** If you encounter issues with `fitz`, install it as `PyMuPDF`:
```bash
pip install PyMuPDF
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root directory:

```bash
# Windows (copy from example)
copy env.example .env

# macOS/Linux (copy from example)
cp env.example .env
```

Alternatively, create it manually:

```bash
# Windows
type nul > .env

# macOS/Linux
touch .env
```

Then add the following environment variables to `.env`:

```env
# Anthropic API Key (required for PDF extraction)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Django Settings (optional, defaults are used)
SECRET_KEY=your-secret-key-here
DEBUG=True

# Email Configuration (optional, for email notifications)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com
```

**Getting an Anthropic API Key:**
1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and add it to your `.env` file

### 5. Update requirements.txt (if needed)

The project may require additional dependencies. If you encounter import errors, install:

```bash
pip install sentence-transformers faiss-cpu numpy anthropic langchain
```

### 6. Run Database Migrations

```bash
python manage.py migrate
```

### 7. Create a Superuser (Optional)

To access the Django admin interface:

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 8. Collect Static Files

```bash
python manage.py collectstatic
```

### 9. Start Redis Server

**Windows:**
- If using Docker: Ensure Redis container is running
- If using WSL: `redis-server`
- If installed natively: Start Redis service

**macOS:**
```bash
brew services start redis
# or
redis-server
```

**Linux:**
```bash
sudo systemctl start redis
# or
redis-server
```

### 10. Start Celery Worker

Open a **new terminal window** (keep Redis running) and activate your virtual environment:

```bash
# Activate virtual environment (same as step 2)
celery -A fundapp worker --loglevel=info
```

### 11. Start Django Development Server

In another terminal window (keep Redis and Celery running):

```bash
# Activate virtual environment
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## Running the Application

You need **three terminals/sessions** running simultaneously:

1. **Terminal 1:** Redis Server
   ```bash
   redis-server
   ```

2. **Terminal 2:** Celery Worker
   ```bash
   celery -A fundapp worker --loglevel=info
   ```

3. **Terminal 3:** Django Server
   ```bash
   python manage.py runserver
   ```

## Usage

1. Navigate to `http://127.0.0.1:8000/` in your browser
2. Log in (if required) or create an account
3. Upload a fund prospectus PDF
4. The system will automatically extract structured information using AI
5. View extraction results and fund summaries

## Project Structure

```
Aletheia/
├── fundapp/           # Django project settings
│   ├── settings.py    # Main settings file
│   ├── celery.py      # Celery configuration
│   └── urls.py        # URL routing
├── funds/             # Main application
│   ├── models.py      # Database models
│   ├── views.py       # View functions
│   ├── tasks.py       # Celery tasks
│   ├── ml_extractor.py # AI extraction logic
│   └── templates/     # HTML templates
├── pdfs/              # Uploaded PDF files storage
├── db.sqlite3         # SQLite database
├── requirements.txt   # Python dependencies
└── manage.py          # Django management script
```

## Troubleshooting

### Redis Connection Error
- Ensure Redis is running: `redis-cli ping` should return `PONG`
- Check if Redis is running on port 6379 (default)
- Verify Redis connection in `fundapp/settings.py`

### Celery Not Processing Tasks
- Ensure Celery worker is running
- Check that Redis is accessible
- Verify Celery configuration in `fundapp/celery.py`

### Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Install missing packages manually if needed
- Check Python version compatibility (3.8+)

### Anthropic API Errors
- Verify `ANTHROPIC_API_KEY` is set in `.env` file
- Check API key validity in Anthropic Console
- Ensure you have sufficient API credits

### Email Not Sending
- Configure email settings in `.env` file
- For Gmail, use an App Password (not your regular password)
- Update `DEFAULT_FROM_EMAIL` in settings

### Database Errors
- Run migrations: `python manage.py migrate`
- Check database file permissions
- Delete `db.sqlite3` and re-run migrations if needed (⚠️ this deletes data)

## Development Notes

- The application uses **Celery** for asynchronous PDF processing
- **Redis** serves as the message broker and result backend
- **Anthropic Claude API** is used for AI-powered field extraction
- **FAISS** and **Sentence Transformers** are used for semantic search
- PDFs are stored in the `pdfs/` directory

## Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [Redis Documentation](https://redis.io/docs/)
- [Anthropic API Documentation](https://docs.anthropic.com/)

## Support

For issues or questions, please refer to the project documentation or contact the development team.

