# Celery and Redis: Detailed Explanation for Aletheia

## Table of Contents
1. [Introduction](#introduction)
2. [Why Celery and Redis?](#why-celery-and-redis)
3. [Celery Deep Dive](#celery-deep-dive)
4. [Redis Deep Dive](#redis-deep-dive)
5. [How They Work Together](#how-they-work-together)
6. [Specific Implementation in Aletheia](#specific-implementation-in-aletheia)
7. [Workflow Diagrams](#workflow-diagrams)
8. [Configuration Details](#configuration-details)
9. [Monitoring and Debugging](#monitoring-and-debugging)
10. [Common Patterns and Best Practices](#common-patterns-and-best-practices)

---

## Introduction

In the Aletheia project, **Celery** and **Redis** work together as a distributed task queue system that enables asynchronous processing of long-running operations, specifically PDF extraction tasks that involve AI-powered field extraction.

### The Problem They Solve

Without Celery and Redis:
```
User uploads PDF → Django view processes → Blocks for 30-60 seconds → User waits → Response
❌ User sees browser "loading" for too long
❌ HTTP request timeout risks
❌ Can't handle multiple uploads concurrently
❌ Server resources tied up
❌ No way to track progress
❌ API rate limiting becomes problematic
```

With Celery and Redis:
```
User uploads PDF → Django view queues task → Immediate response → User sees progress
✅ User gets instant response
✅ Task runs in background
✅ Can handle many uploads simultaneously
✅ Server remains responsive
✅ Progress tracking possible
✅ Rate limiting managed gracefully
```

---

## Why Celery and Redis?

### The Need for Asynchronous Processing

**PDF Extraction is Time-Consuming:**
1. PDF text extraction: ~2-5 seconds
2. Text chunking and embedding: ~3-5 seconds
3. 13 LLM API calls (with 2s delays): ~26+ seconds minimum
4. Database operations: ~1-2 seconds
5. **Total: 30-60+ seconds per PDF**

If this ran synchronously in a Django view:
- User's browser would timeout
- Server would be blocked
- Can't process multiple PDFs concurrently
- Poor user experience

### Why Celery?

**Celery** is a distributed task queue framework that:
- Allows tasks to run asynchronously in the background
- Scales horizontally (multiple workers)
- Provides task scheduling capabilities
- Handles task retries and error handling
- Enables task prioritization
- Supports periodic tasks (cron-like)

### Why Redis?

**Redis** is an in-memory data structure store that serves as:
- **Message Broker**: Routes tasks from Django to Celery workers
- **Result Backend**: Stores task results and status
- **Fast and Reliable**: In-memory storage ensures low latency
- **Simple Setup**: Easier than RabbitMQ for this use case
- **Lightweight**: Perfect for development and small-medium production

---

## Celery Deep Dive

### What is Celery?

Celery is a **distributed task queue** that uses a message-passing architecture. It's like a "to-do list" for your application that gets processed by worker processes independently of your web server.

### Core Concepts

#### 1. **Celery Application (App)**
```python
# fundapp/celery.py
from celery import Celery

app = Celery('fundapp')  # Create Celery app instance
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()  # Auto-discover tasks in INSTALLED_APPS
```

**Purpose:**
- Central configuration point
- Connects Django to Celery
- Auto-discovers task definitions across the project

#### 2. **Tasks**

Tasks are functions decorated with `@shared_task` or `@app.task` that can be executed asynchronously.

```python
# funds/tasks.py
from celery import shared_task

@shared_task
def run_extraction_task(pdf_upload_id, admin_email):
    # This function runs in a separate worker process
    # Not in the Django request/response cycle
    ...
    return True
```

**Key Characteristics:**
- **Decoupled**: Runs in separate process from web server
- **Asynchronous**: Doesn't block the HTTP request
- **Distributed**: Can run on different machines
- **Retriable**: Can be retried on failure

#### 3. **Workers**

Workers are processes that:
- Listen to the message broker (Redis)
- Pick up tasks from the queue
- Execute the task function
- Send results back to the result backend

```bash
# Starting a worker
celery -A fundapp worker --loglevel=info
```

**Worker Process Flow:**
```
Worker starts → Connects to Redis → Listens for tasks → 
Receives task → Executes function → Stores result → Awaits next task
```

#### 4. **Task States**

Tasks go through various states:

1. **PENDING**: Task is waiting to be executed
2. **STARTED**: Task has been started by a worker
3. **SUCCESS**: Task executed successfully
4. **FAILURE**: Task execution failed
5. **RETRY**: Task is being retried
6. **REVOKED**: Task was cancelled

### Celery Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Django Application                        │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  View: pdf_upload_view()                             │  │
│  │                                                       │  │
│  │  run_extraction_task.delay(pdf_id, email)            │  │
│  │  └──> Serializes task                                │  │
│  │  └──> Sends to broker (Redis)                        │  │
│  │  └──> Returns immediately with AsyncResult           │  │
│  └──────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            │ Task Message (JSON)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     Redis Broker                             │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Task Queue:                                         │  │
│  │  {                                                    │  │
│  │    "task": "funds.tasks.run_extraction_task",        │  │
│  │    "id": "abc123...",                                │  │
│  │    "args": [123, "email@example.com"],              │  │
│  │    "kwargs": {},                                     │  │
│  │    "state": "PENDING"                                │  │
│  │  }                                                    │  │
│  └──────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            │ Worker picks up task
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Celery Worker Process                     │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  1. Deserialize task message                         │  │
│  │  2. Import task function                             │  │
│  │  3. Execute: run_extraction_task(pdf_id, email)      │  │
│  │  4. Update state: STARTED → SUCCESS                  │  │
│  │  5. Store result in result backend                   │  │
│  └──────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            │ Result stored
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  Redis Result Backend                        │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Result Storage:                                     │  │
│  │  {                                                    │  │
│  │    "task_id": "abc123...",                           │  │
│  │    "status": "SUCCESS",                              │  │
│  │    "result": true,                                   │  │
│  │    "traceback": null                                 │  │
│  │  }                                                    │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Task Execution in Detail

#### Task Invocation

**Synchronous (Blocking):**
```python
result = run_extraction_task(pdf_upload_id, email)
# Waits for completion - blocks execution
```

**Asynchronous (Non-blocking):**
```python
result = run_extraction_task.delay(pdf_upload_id, email)
# Returns immediately with AsyncResult object
# Task runs in background
```

**AsyncResult Object:**
```python
result = run_extraction_task.delay(pdf_upload_id, email)
task_id = result.id  # Unique task identifier
state = result.state  # "PENDING", "SUCCESS", etc.
value = result.get()  # Blocks until task completes, returns result
```

#### Task Serialization

When you call `.delay()`, Celery:
1. **Serializes** the function name and arguments
2. **Sends** serialized message to Redis
3. **Returns** immediately with AsyncResult

The serialized message looks like:
```json
{
  "task": "funds.tasks.run_extraction_task",
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "args": [123],
  "kwargs": {"admin_email": "user@example.com"},
  "retries": 0,
  "eta": null,
  "expires": null
}
```

---

## Redis Deep Dive

### What is Redis?

**Redis** (Remote Dictionary Server) is an in-memory data structure store used as:
- Database
- Cache
- Message broker
- Session store

In Aletheia, Redis serves as both **message broker** and **result backend**.

### Redis as Message Broker

**Message Broker Role:**
- Receives task messages from Django
- Stores them in queues
- Delivers them to Celery workers
- Ensures no tasks are lost

**How it works:**
```
Django sends task → Redis receives → Stores in queue → Worker polls → Worker receives → Acknowledges
```

**Redis Data Structures Used:**
1. **Lists**: Used as queues (FIFO - First In First Out)
2. **Sets**: Track active tasks
3. **Hashes**: Store task metadata

**Internal Queue Structure:**
```
Redis Queue (List):
[Task 3] ← [Task 2] ← [Task 1]  (FIFO - oldest first)

Workers poll from left (oldest tasks first)
```

### Redis as Result Backend

**Result Backend Role:**
- Stores task execution results
- Tracks task state (PENDING, SUCCESS, FAILURE)
- Allows querying task status
- Stores results for retrieval

**Data Storage:**
```
Redis Keys:
- celery-task-meta-{task_id}: Stores result, state, traceback
- celery-task-state-{task_id}: Quick state lookup

Example:
Key: "celery-task-meta-abc123..."
Value: {
  "status": "SUCCESS",
  "result": true,
  "traceback": null,
  "date_done": "2024-01-15T10:30:00Z"
}
```

### Redis Configuration in Aletheia

```python
# fundapp/settings.py
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
```

**Connection String Breakdown:**
- `redis://`: Protocol
- `localhost`: Host (127.0.0.1)
- `6379`: Default Redis port
- `/0`: Database number (Redis has 16 databases, 0-15)

**Why Same Database (0)?**
- For development: Simple and sufficient
- Both broker and results can share same DB
- In production, consider separate databases

### Redis Data Flow

#### When Task is Created:
```
1. Django calls: run_extraction_task.delay(...)
2. Celery serializes task
3. Celery sends to Redis:
   - Pushes to queue list
   - Creates task state key
   - Sets state to "PENDING"
4. Returns AsyncResult to Django
```

#### When Worker Picks Up Task:
```
1. Worker polls Redis queue
2. Redis pops task from queue (atomic operation)
3. Worker updates state to "STARTED"
4. Worker executes task
5. Worker updates state to "SUCCESS" or "FAILURE"
6. Worker stores result in Redis
```

#### When Checking Task Status:
```
1. Django calls: AsyncResult(task_id).state
2. Celery queries Redis
3. Redis returns stored state
4. Django receives current status
```

---

## How They Work Together

### The Complete Flow

```
┌──────────────────────────────────────────────────────────────┐
│  STEP 1: User Uploads PDF                                    │
│                                                              │
│  User → Browser → Django View                                │
│         POST /upload/                                        │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 2: Django Creates PDFUpload                            │
│                                                              │
│  pdf_upload_view()                                           │
│  └──> PDFUpload.objects.create(...)                          │
│  └──> Saves PDF file to disk                                 │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           │ post_save signal triggered
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 3: Signal Handler Triggers Celery Task                 │
│                                                              │
│  signals.py:                                                 │
│  run_extraction_task.delay(pdf_upload_id, email)             │
│  └──> Celery serializes task                                 │
│  └──> Creates AsyncResult with task_id                       │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           │ Task message sent to Redis
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 4: Redis Receives and Stores Task                      │
│                                                              │
│  Redis Broker:                                               │
│  └──> Adds task to queue (List)                              │
│  └──> Creates state key: "PENDING"                           │
│  └──> Stores task metadata                                   │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           │ Django returns response immediately
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 5: Django Returns Response to User                     │
│                                                              │
│  Response:                                                   │
│  └──> Redirects to progress page                             │
│  └──> Includes task_id in URL                                │
│  └──> User sees "Processing..." immediately                  │
└──────────────────────────────────────────────────────────────┘

                           (Meanwhile, in background...)

┌──────────────────────────────────────────────────────────────┐
│  STEP 6: Celery Worker Picks Up Task                         │
│                                                              │
│  Worker Process:                                             │
│  └──> Polls Redis queue                                      │
│  └──> Receives task message                                  │
│  └──> Deserializes task                                      │
│  └──> Updates state to "STARTED"                             │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 7: Worker Executes Extraction                          │
│                                                              │
│  run_extraction_task() function:                             │
│  └──> Loads PDFUpload from database                          │
│  └──> Calls extract_fields_from_pdf()                        │
│       ├──> Extracts text from PDF                            │
│       ├──> Chunks text                                       │
│       ├──> Generates embeddings                              │
│       ├──> Creates FAISS index                               │
│       └──> For each field (13 fields):                       │
│           ├──> Semantic search                               │
│           ├──> Calls Claude API                              │
│           └──> Stores result                                 │
│  └──> Creates/updates Fund in database                       │
│  └──> Creates ExtractedField records                         │
│  └──> Sends email notification                               │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           │ Result stored
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 8: Worker Stores Result in Redis                       │
│                                                              │
│  Redis Result Backend:                                       │
│  └──> Updates state to "SUCCESS"                             │
│  └──> Stores result value (True)                             │
│  └──> Stores completion timestamp                            │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           │ User polls status
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 9: User Polls Task Status                              │
│                                                              │
│  Browser (JavaScript):                                       │
│  └──> AJAX GET /task-status/{task_id}/                      │
│                                                              │
│  Django View (task_status):                                  │
│  └──> AsyncResult(task_id).state                            │
│  └──> Queries Redis for current state                        │
│  └──> Returns JSON: {"state": "SUCCESS"}                     │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           │ Redirect on success
                           ▼
┌──────────────────────────────────────────────────────────────┐
│  STEP 10: User Sees Results                                  │
│                                                              │
│  Browser:                                                    │
│  └──> Redirects to fund details page                         │
│  └──> Displays extracted data                                │
│  └──> Shows charts and metrics                               │
└──────────────────────────────────────────────────────────────┘
```

### Communication Patterns

#### 1. **Django → Redis (Task Creation)**
```python
# Django code
result = run_extraction_task.delay(123, "email@example.com")

# What happens:
# 1. Celery serializes: {"task": "funds.tasks.run_extraction_task", "args": [123, "email"], ...}
# 2. Sends to Redis: LPUSH celery queue [serialized_task]
# 3. Creates state: SET celery-task-state-{task_id} "PENDING"
# 4. Returns AsyncResult object immediately
```

#### 2. **Redis → Worker (Task Delivery)**
```python
# Worker process (running separately)
# Continuously polling Redis:

while True:
    # BRPOP: Blocking Right Pop (waits for task)
    task_message = redis.brpop('celery', timeout=5)
    if task_message:
        # Deserialize and execute
        execute_task(task_message)
```

#### 3. **Worker → Redis (Result Storage)**
```python
# After task completion
# Worker updates Redis:

redis.set(
    f"celery-task-meta-{task_id}",
    json.dumps({
        "status": "SUCCESS",
        "result": True,
        "date_done": datetime.now().isoformat()
    })
)
```

#### 4. **Django ← Redis (Status Check)**
```python
# Django view
result = AsyncResult(task_id)
state = result.state  # Queries Redis for current state

# Redis lookup:
# GET celery-task-state-{task_id} → "SUCCESS"
```

---

## Specific Implementation in Aletheia

### Configuration Files

#### 1. **Celery App Configuration** (`fundapp/celery.py`)
```python
import os
from celery import Celery

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fundapp.settings')

# Create Celery app instance
app = Celery('fundapp')

# Load configuration from Django settings
# Looks for settings starting with 'CELERY_'
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps
# Looks for tasks.py files and @shared_task decorated functions
app.autodiscover_tasks()
```

**What this does:**
- Creates the Celery application instance
- Connects to Django settings
- Automatically finds all tasks in the project
- Makes tasks available to workers

#### 2. **Django Settings** (`fundapp/settings.py`)
```python
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
CELERY_WORKER_POOL = 'solo'
```

**Configuration Explained:**

**CELERY_BROKER_URL:**
- Where Celery sends tasks (message broker)
- `redis://`: Protocol
- `localhost:6379`: Redis server location
- `/0`: Redis database number

**CELERY_RESULT_BACKEND:**
- Where results are stored
- Same Redis instance, same database
- Workers write results here
- Django reads from here

**CELERY_WORKER_POOL:**
- Worker process pool type
- `'solo'`: Single-threaded (Windows compatibility)
- `'prefork'`: Multi-process (Linux/Mac, better performance)
- `'gevent'`: Green threads (async I/O)

#### 3. **Task Definition** (`funds/tasks.py`)
```python
from celery import shared_task
from .ml_extractor import extract_fields_from_pdf
from .models import PDFUpload, Fund, ExtractedField
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def run_extraction_task(pdf_upload_id, admin_email):
    """
    Asynchronous task to extract fields from PDF.
    
    This runs in a separate worker process, not blocking the web server.
    
    Args:
        pdf_upload_id: ID of the PDFUpload instance
        admin_email: Email address for notification
        
    Returns:
        bool: True on success
    """
    # 1. Load the PDF upload record
    pdf_upload = PDFUpload.objects.get(id=pdf_upload_id)
    
    # 2. Run the ML extraction (takes 30-60 seconds)
    extracted = extract_fields_from_pdf(pdf_upload.pdf_file.path)
    
    # 3. Extract or create fund
    fund_name_val = extracted.get("Fund Name", {})
    fund_name = (
        fund_name_val.get("answer")
        if isinstance(fund_name_val, dict) and "answer" in fund_name_val
        else fund_name_val
    )
    if not fund_name:
        fund_name = "Unknown Fund"
    fund, _ = Fund.objects.get_or_create(name=fund_name)
    
    # 4. Link PDF to fund
    pdf_upload.fund = fund
    pdf_upload.save()
    
    # 5. Save extracted fields
    for field_name, value in extracted.items():
        val = value.get("answer") if isinstance(value, dict) and "answer" in value else value
        ExtractedField.objects.update_or_create(
            fund=fund,
            field_name=field_name,
            defaults={'value': val}
        )
    
    # 6. Send email notification
    if admin_email and settings.DEFAULT_FROM_EMAIL:
        try:
            send_mail(
                subject="Extraction Complete",
                message=f"Extraction complete for {fund_name}.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[admin_email]
            )
        except Exception as e:
            print(f"Failed to send email: {e}")
    
    return True
```

**Key Points:**
- `@shared_task`: Makes task available to all Celery apps
- Arguments must be serializable (no Django model instances)
- Database queries use IDs, then fetch models in task
- Email failures don't fail the task
- Returns simple value (True) - stored in Redis

#### 4. **Signal Integration** (`funds/signals.py`)
```python
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import PDFUpload
from .tasks import run_extraction_task

@receiver(post_save, sender=PDFUpload)
def run_extraction_on_pdf_upload(sender, instance, created, **kwargs):
    """
    Signal handler that triggers extraction when PDF is uploaded.
    
    Runs automatically after PDFUpload.save() is called.
    Only triggers for new uploads (created=True).
    """
    if created:
        # Use Celery task for async processing
        # Avoids blocking and handles rate limits
        admin_email = "mayursk2000@gmail.com"
        run_extraction_task.delay(instance.id, admin_email)
```

**Signal Flow:**
```
PDFUpload.save() → Django ORM → post_save signal emitted → 
Signal handler receives → Checks created=True → 
Calls run_extraction_task.delay() → Task queued in Redis
```

### Running the System

#### 1. **Start Redis**
```bash
# Terminal 1
redis-server

# Verify it's running
redis-cli ping
# Should return: PONG
```

#### 2. **Start Celery Worker**
```bash
# Terminal 2
# Activate virtual environment first
celery -A fundapp worker --loglevel=info

# Output shows:
# - Worker started
# - Connected to redis://localhost:6379/0
# - Registered tasks: funds.tasks.run_extraction_task
# - Ready to process tasks
```

**Worker Options:**
```bash
# With more verbose logging
celery -A fundapp worker --loglevel=debug

# With concurrency (Linux/Mac)
celery -A fundapp worker --loglevel=info --concurrency=4

# With specific queue
celery -A fundapp worker --loglevel=info -Q extraction_queue
```

#### 3. **Start Django Server**
```bash
# Terminal 3
python manage.py runserver

# Django can now queue tasks
# Worker will pick them up automatically
```

### Task Status Checking

#### In Views (`funds/views.py`)
```python
from celery.result import AsyncResult
from django.http import JsonResponse

def task_status(request, task_id):
    """
    AJAX endpoint to check task status.
    Polled by JavaScript on progress page.
    """
    result = AsyncResult(task_id)
    
    # Query Redis for current state
    return JsonResponse({
        'state': result.state,  # PENDING, STARTED, SUCCESS, FAILURE
        'ready': result.ready(),  # True if task completed (success or failure)
    })
```

#### In JavaScript (Progress Page)
```javascript
// Poll task status every 2 seconds
const taskId = '{{ task_id }}';
const checkStatus = setInterval(() => {
    fetch(`/task-status/${taskId}/`)
        .then(response => response.json())
        .then(data => {
            if (data.state === 'SUCCESS') {
                clearInterval(checkStatus);
                window.location.href = '/results/';
            } else if (data.state === 'FAILURE') {
                clearInterval(checkStatus);
                alert('Extraction failed');
            }
        });
}, 2000);
```

---

## Workflow Diagrams

### Detailed Task Lifecycle

```
┌──────────────────────────────────────────────────────────────┐
│  TASK CREATION PHASE                                         │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Django View:                                                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  result = run_extraction_task.delay(id, email)       │   │
│  │  └──> Celery serializes:                             │   │
│  │       {                                               │   │
│  │         "task": "funds.tasks.run_extraction_task",    │   │
│  │         "id": "abc123-...",                          │   │
│  │         "args": [123],                                │   │
│  │         "kwargs": {"admin_email": "..."},            │   │
│  │         "retries": 0                                  │   │
│  │       }                                               │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           │ Serialized message               │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Redis Broker:                                        │   │
│  │  LPUSH celery [task_message]                         │   │
│  │  SET celery-task-state-abc123... "PENDING"           │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           │ Returns AsyncResult              │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Django receives:                                     │   │
│  │  AsyncResult(id="abc123...", state="PENDING")        │   │
│  │  └──> Returns immediately, doesn't wait               │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  TASK EXECUTION PHASE                                        │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Celery Worker (separate process):                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  while True:                                          │   │
│  │    task = BRPOP celery  # Blocking pop from queue    │   │
│  │    if task:                                           │   │
│  │      └──> Deserialize task message                    │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Update State:                                        │   │
│  │  SET celery-task-state-abc123... "STARTED"           │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Execute Task Function:                               │   │
│  │  run_extraction_task(123, "email@...")                │   │
│  │  └──> Load PDFUpload                                  │   │
│  │  └──> Run ML extraction (30-60 seconds)               │   │
│  │  └──> Save to database                                │   │
│  │  └──> Send email                                      │   │
│  │  └──> Return True                                     │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Store Result:                                        │   │
│  │  SET celery-task-meta-abc123... {                     │   │
│  │    "status": "SUCCESS",                               │   │
│  │    "result": true,                                    │   │
│  │    "date_done": "2024-01-15T10:30:00Z"                │   │
│  │  }                                                    │   │
│  │  SET celery-task-state-abc123... "SUCCESS"            │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  STATUS CHECK PHASE                                          │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  User's Browser (JavaScript):                                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  setInterval(() => {                                  │   │
│  │    fetch('/task-status/abc123.../')                   │   │
│  │  }, 2000)                                             │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           │ HTTP GET request                 │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Django View (task_status):                           │   │
│  │  result = AsyncResult('abc123...')                    │   │
│  │  state = result.state  # Query Redis                  │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           │ Query Redis                      │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Redis Lookup:                                        │   │
│  │  GET celery-task-state-abc123...                      │   │
│  │  └──> Returns: "SUCCESS"                              │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           │ JSON response                    │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Response to Browser:                                 │   │
│  │  {"state": "SUCCESS", "ready": true}                  │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           │ JavaScript redirects             │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Browser redirects to results page                    │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## Configuration Details

### Redis Configuration

#### Connection Options
```python
# Single Redis instance
CELERY_BROKER_URL = 'redis://localhost:6379/0'

# With password
CELERY_BROKER_URL = 'redis://:password@localhost:6379/0'

# With specific database
CELERY_BROKER_URL = 'redis://localhost:6379/1'  # Database 1 instead of 0

# Remote Redis
CELERY_BROKER_URL = 'redis://redis.example.com:6379/0'

# Redis Sentinel (High Availability)
CELERY_BROKER_URL = 'sentinel://localhost:26379/0;sentinel://localhost:26380/0'
```

#### Separate Databases (Recommended for Production)
```python
# Broker (task queue)
CELERY_BROKER_URL = 'redis://localhost:6379/0'

# Result backend (results storage)
CELERY_RESULT_BACKEND = 'redis://localhost:6379/1'
```

### Celery Configuration Options

#### Task Settings
```python
# Task time limits
CELERY_TASK_TIME_LIMIT = 3600  # Hard time limit (kills task after 1 hour)
CELERY_TASK_SOFT_TIME_LIMIT = 1800  # Soft limit (raises exception, can handle)

# Task retry
CELERY_TASK_ACKS_LATE = True  # Acknowledge after task completes
CELERY_TASK_REJECT_ON_WORKER_LOST = True  # Retry if worker dies

# Task serialization
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']

# Task result expiration
CELERY_RESULT_EXPIRES = 3600  # Results expire after 1 hour
```

#### Worker Settings
```python
# Concurrency
CELERY_WORKER_CONCURRENCY = 4  # Number of worker processes/threads

# Pool type
CELERY_WORKER_POOL = 'prefork'  # Multi-process (Linux/Mac)
# CELERY_WORKER_POOL = 'solo'    # Single-threaded (Windows)
# CELERY_WORKER_POOL = 'gevent'  # Green threads (async I/O)

# Prefetch
CELERY_WORKER_PREFETCH_MULTIPLIER = 4  # Prefetch 4 tasks per worker
```

---

## Monitoring and Debugging

### Checking Redis Contents

#### Using Redis CLI
```bash
# Connect to Redis
redis-cli

# List all keys
KEYS *

# Check queue length
LLEN celery

# View queue contents
LRANGE celery 0 -1

# Check task state
GET celery-task-state-{task_id}

# Check task result
GET celery-task-meta-{task_id}

# Monitor commands in real-time
MONITOR
```

#### Using Python
```python
import redis

r = redis.Redis(host='localhost', port=6379, db=0)

# Queue length
queue_length = r.llen('celery')
print(f"Tasks in queue: {queue_length}")

# Get all task states
keys = r.keys('celery-task-state-*')
for key in keys:
    state = r.get(key)
    print(f"{key}: {state}")
```

### Monitoring Celery Workers

#### Flower (Web-based Monitoring)
```bash
# Install Flower
pip install flower

# Start Flower
celery -A fundapp flower

# Access at http://localhost:5555
```

**Flower Features:**
- Real-time worker status
- Task monitoring
- Task history
- Worker statistics
- Task details and results

#### Command Line Monitoring
```bash
# Active tasks
celery -A fundapp inspect active

# Registered tasks
celery -A fundapp inspect registered

# Worker stats
celery -A fundapp inspect stats

# Scheduled tasks
celery -A fundapp inspect scheduled
```

### Debugging Tasks

#### Viewing Task Logs
```bash
# Worker logs show task execution
celery -A fundapp worker --loglevel=debug

# Output shows:
# - Task received
# - Task started
# - Task progress (if logged)
# - Task succeeded/failed
# - Task traceback (if failed)
```

#### Handling Task Failures
```python
@shared_task(bind=True, max_retries=3)
def run_extraction_task(self, pdf_upload_id, admin_email):
    try:
        # Task logic
        ...
    except Exception as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60)
```

---

## Common Patterns and Best Practices

### 1. **Task Idempotency**
Make tasks safe to retry:
```python
@shared_task
def run_extraction_task(pdf_upload_id, admin_email):
    # Use update_or_create to avoid duplicates
    ExtractedField.objects.update_or_create(
        fund=fund,
        field_name=field_name,
        defaults={'value': val}
    )
```

### 2. **Error Handling**
```python
@shared_task(bind=True)
def run_extraction_task(self, pdf_upload_id, admin_email):
    try:
        # Task logic
        ...
    except PDFUpload.DoesNotExist:
        # Don't retry - task will fail permanently
        raise
    except APIError as exc:
        # Retry API errors
        raise self.retry(exc=exc, countdown=60, max_retries=3)
    except Exception as exc:
        # Log and re-raise
        logger.error(f"Task failed: {exc}")
        raise
```

### 3. **Progress Updates**
```python
@shared_task(bind=True)
def run_extraction_task(self, pdf_upload_id, admin_email):
    # Update progress
    self.update_state(
        state='PROGRESS',
        meta={'current': 5, 'total': 13, 'status': 'Processing fields...'}
    )
```

### 4. **Task Chaining**
```python
# Execute tasks sequentially
chain(
    extract_text.s(pdf_id),
    chunk_text.s(),
    extract_fields.s()
).apply_async()
```

### 5. **Task Groups** (Parallel Execution)
```python
from celery import group

# Execute multiple tasks in parallel
job = group(
    extract_field.s(pdf_id, 'Fund Name'),
    extract_field.s(pdf_id, 'Sponsor'),
    extract_field.s(pdf_id, 'Inception Year'),
)
result = job.apply_async()
```

### Production Best Practices

1. **Separate Redis Databases**: Use different DB numbers for broker and results
2. **Connection Pooling**: Redis connection pooling for better performance
3. **Result Expiration**: Set result expiration to prevent memory buildup
4. **Worker Scaling**: Run multiple workers on different machines
5. **Monitoring**: Use Flower or similar for production monitoring
6. **Error Tracking**: Integrate with Sentry for error tracking
7. **Task Prioritization**: Use different queues for different priorities
8. **Rate Limiting**: Implement rate limiting at task level

---

## Summary

**Celery** and **Redis** work together to enable asynchronous task processing in Aletheia:

- **Celery** provides the framework for running background tasks
- **Redis** provides the infrastructure (message broker + result backend)
- Together, they allow PDF extraction to run without blocking the web server
- Users get instant responses while processing happens in the background
- The system can scale horizontally by adding more workers
- Task status can be tracked and monitored in real-time

This architecture is essential for Aletheia because PDF extraction is a time-consuming operation (30-60 seconds) that would otherwise make the application unresponsive.

