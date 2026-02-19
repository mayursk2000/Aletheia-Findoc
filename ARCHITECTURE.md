# Aletheia - Architecture & System Design Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Patterns](#architecture-patterns)
3. [Technology Stack](#technology-stack)
4. [High-Level Design (HLD)](#high-level-design-hld)
5. [Low-Level Design (LLD)](#low-level-design-lld)
6. [Data Flow](#data-flow)
7. [Database Schema](#database-schema)
8. [Component Details](#component-details)
9. [External Integrations](#external-integrations)
10. [Deployment Architecture](#deployment-architecture)

---

## System Overview

**Aletheia** is an AI-powered fund prospectus extraction system that automatically extracts structured financial information from PDF documents using RAG (Retrieval-Augmented Generation) with Anthropic's Claude API.

### Core Functionality
- PDF document upload and storage
- Asynchronous AI-powered field extraction
- Structured data storage and management
- Fund information visualization and comparison
- User authentication and authorization

### Key Features
- 13 predefined financial field extractions
- Semantic search using FAISS vector database
- Rate-limited API calls with retry logic
- Fallback extraction methods for robustness
- Real-time extraction progress tracking
- Email notifications on completion

---

## Architecture Patterns

### 1. **Model-View-Template (MVT) Pattern**
Django's built-in pattern for organizing code:
- **Models**: Data layer (`funds/models.py`)
- **Views**: Business logic layer (`funds/views.py`)
- **Templates**: Presentation layer (`funds/templates/`)

### 2. **Asynchronous Task Processing Pattern**
Using Celery for long-running operations:
- Prevents blocking web requests
- Handles API rate limiting
- Enables scalability

### 3. **Retrieval-Augmented Generation (RAG)**
For efficient PDF information extraction:
- Document chunking and embedding
- Semantic search using FAISS
- Context-aware LLM queries

### 4. **Signal-Based Event Handling**
Django signals for automatic task triggering:
- `post_save` signal on PDFUpload creation
- Decoupled component communication

---

## Technology Stack

### Backend Framework
- **Django 5.2.3**: Web framework
- **Python 3.8+**: Programming language

### Task Queue & Message Broker
- **Celery**: Asynchronous task queue
- **Redis**: Message broker and result backend

### Database
- **SQLite3**: Primary database (development)
- **PostgreSQL/MySQL**: Recommended for production

### AI/ML Components
- **Anthropic Claude API** (claude-3-7-sonnet-20250219): LLM for extraction
- **Sentence Transformers** (all-MiniLM-L6-v2): Text embeddings
- **FAISS-CPU**: Vector similarity search
- **LangChain**: Text splitting utilities

### PDF Processing
- **PyMuPDF (fitz)**: PDF text extraction

### Infrastructure
- **Gunicorn**: WSGI HTTP server (production)
- **python-dotenv**: Environment configuration

### Frontend
- **HTML/CSS/JavaScript**: Template-based rendering
- **Bootstrap** (implied from templates): UI framework

---

## High-Level Design (HLD)

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Browser                           │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Django Web Application                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    URL Router Layer                       │  │
│  │              (fundapp/urls.py, funds/urls.py)            │  │
│  └───────────────────┬──────────────────────────────────────┘  │
│                      │                                           │
│  ┌───────────────────▼──────────────────────────────────────┐  │
│  │                   View Layer (MVC)                        │  │
│  │                  (funds/views.py)                         │  │
│  │  • Authentication & Authorization                         │  │
│  │  • Request Handling                                       │  │
│  │  • Response Rendering                                     │  │
│  └───────────┬──────────────────────────┬───────────────────┘  │
│              │                          │                       │
│  ┌───────────▼──────────┐   ┌──────────▼──────────┐          │
│  │   Model Layer        │   │  Form Layer         │          │
│  │  (funds/models.py)   │   │ (funds/forms.py)    │          │
│  │  • Fund              │   │ • PDFUploadForm     │          │
│  │  • PDFUpload         │   │                     │          │
│  │  • ExtractedField    │   │                     │          │
│  └───────────┬──────────┘   └─────────────────────┘          │
│              │                                                 │
│  ┌───────────▼──────────────────────────────────────────────┐  │
│  │              Django ORM / Database Layer                  │  │
│  └──────────────────────┬───────────────────────────────────┘  │
└─────────────────────────┼───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SQLite Database                             │
│  • funds_fund                                                   │
│  • funds_pdfupload                                              │
│  • funds_extractedfield                                         │
│  • auth_user                                                    │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    Celery Task Queue                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │            Celery Worker Process                          │  │
│  │  • run_extraction_task (funds/tasks.py)                  │  │
│  └───────────────────┬──────────────────────────────────────┘  │
└──────────────────────┼──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│              ML Extraction Pipeline                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │         PDF Processing (ml_extractor.py)                  │  │
│  │  1. PDF Text Extraction (PyMuPDF)                        │  │
│  │  2. Text Chunking (LangChain)                            │  │
│  │  3. Embedding Generation (Sentence Transformers)         │  │
│  │  4. FAISS Index Creation                                  │  │
│  │  5. Semantic Search for Context Retrieval                │  │
│  │  6. LLM Extraction (Anthropic Claude)                    │  │
│  │  7. Fallback Extraction (Regex Patterns)                 │  │
│  └───────────────────┬──────────────────────────────────────┘  │
└──────────────────────┼──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                 External Services                                │
│  • Anthropic Claude API (AI extraction)                         │
│  • SMTP Email Server (notifications)                            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         Redis Server                             │
│  • Celery Message Broker                                        │
│  • Task Result Backend                                          │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    File Storage                                  │
│  • pdfs/ directory (uploaded PDFs)                              │
│  • staticfiles/ (collected static files)                        │
└─────────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Upload Flow:
┌─────────┐     ┌─────────┐     ┌──────────┐     ┌─────────┐
│ Browser │────▶│  View   │────▶│   Form   │────▶│  Model  │
└─────────┘     └────┬────┘     └──────────┘     └────┬────┘
                     │                                 │
                     │  Signal                        │
                     ▼                                 ▼
              ┌──────────────┐                ┌──────────────┐
              │   Signal     │                │   Database   │
              │  (signals.py)│                │  (SQLite)    │
              └──────┬───────┘                └──────────────┘
                     │
                     │ Celery Task
                     ▼
              ┌──────────────┐
              │  Celery Task │
              │  (tasks.py)  │
              └──────┬───────┘
                     │
                     ▼
              ┌──────────────┐
              │   ML Extractor│
              │(ml_extractor) │
              └──────┬───────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
   ┌────────┐  ┌─────────┐  ┌──────────┐
   │ PyMuPDF│  │Embedding│  │  Claude  │
   │        │  │ Model   │  │   API    │
   └────────┘  └─────────┘  └──────────┘
```

---

## Low-Level Design (LLD)

### 1. Database Models (Entity Relationship)

#### 1.1 Fund Model
```python
Fund
├── id: BigAutoField (PK)
├── name: CharField(255) - Fund legal name
├── sponsor: CharField(255) - Parent entity
└── inception_year: CharField(4) - Year fund started
```

#### 1.2 PDFUpload Model
```python
PDFUpload
├── id: BigAutoField (PK)
├── fund: ForeignKey(Fund, CASCADE) - Nullable, set after extraction
├── pdf_file: FileField(upload_to='pdfs/') - PDF file path
└── uploaded_at: DateTimeField(auto_now_add) - Upload timestamp
```

#### 1.3 ExtractedField Model
```python
ExtractedField
├── id: BigAutoField (PK)
├── fund: ForeignKey(Fund, CASCADE) - Related fund
├── field_name: CharField(255) - Field identifier
├── value: TextField - Extracted value
├── confirmed: BooleanField(default=False) - User confirmation
├── confirmed_by: ForeignKey(User, SET_NULL) - Confirming user
└── last_edited: DateTimeField(auto_now) - Last modification time
```

#### 1.4 User Model (Django Auth)
```python
User (Django Built-in)
├── id: BigAutoField (PK)
├── username: CharField
├── email: EmailField
├── password: CharField (hashed)
└── ... (other Django auth fields)
```

**Relationships:**
- Fund 1:N PDFUpload (one fund can have multiple PDF uploads)
- Fund 1:N ExtractedField (one fund has multiple extracted fields)
- PDFUpload N:1 Fund (many uploads can belong to one fund)
- ExtractedField N:1 Fund (many fields belong to one fund)
- ExtractedField N:1 User (many fields can be confirmed by users)

### 2. View Layer Architecture

#### 2.1 Authentication Views
- **`login`**: Django's `LoginView` - User authentication
- **`logout`**: Django's `LogoutView` - Session termination
- **Protection**: `@login_required` decorator on protected views

#### 2.2 Core Views

**Upload & Processing:**
- `pdf_upload_view`: Handles PDF upload, triggers extraction task
- `task_status`: AJAX endpoint for task progress
- `progress_page`: Real-time extraction progress UI

**Fund Management:**
- `fund_details`: Detailed fund information view
- `fund_summary_table`: Tabular fund comparison
- `re_extract_fund`: Re-run extraction for existing fund
- `delete_fund`: Fund deletion with cascade

**Dashboard & Navigation:**
- `home`: Landing page with fund preview
- `dashboard`: Overview metrics and recent funds
- `portfolio`: User's fund portfolio view
- `top_funds`: Ranked funds by performance
- `documents`: PDF upload history
- `clients`: Client management (placeholder)
- `settings`: User/system settings

### 3. ML Extraction Pipeline (Detailed)

#### 3.1 Component: `ml_extractor.py`

**Function: `extract_fields_from_pdf(pdf_path: str) -> dict`**

**Process Flow:**
```
Step 1: PDF Text Extraction
├── Input: PDF file path
├── Tool: PyMuPDF (fitz)
├── Process: Iterate pages, extract text
└── Output: Complete text string

Step 2: Text Chunking
├── Tool: LangChain RecursiveCharacterTextSplitter
├── Parameters:
│   ├── chunk_size: 1200 characters
│   ├── chunk_overlap: 80 characters
│   └── separators: ["\n\n", "\n", ".", "!", "?", " "]
└── Output: List of text chunks

Step 3: Embedding Generation
├── Model: SentenceTransformer('all-MiniLM-L6-v2')
├── Input: List of chunks
├── Output: NumPy array of embeddings (n_chunks × 384)

Step 4: FAISS Index Creation
├── Type: IndexFlatL2 (Euclidean distance)
├── Dimension: 384 (embedding dimension)
├── Process: Add all chunk embeddings to index
└── Output: Searchable vector index

Step 5: Field Extraction Loop (for each of 13 fields)
│
├── Sub-step 5.1: Query Embedding
│   ├── Input: Field question text
│   ├── Model: Same SentenceTransformer
│   └── Output: Query embedding vector
│
├── Sub-step 5.2: Semantic Search
│   ├── Input: Query embedding, FAISS index
│   ├── Process: k=7 nearest neighbors
│   ├── Special: Include first chunk for key fields
│   └── Output: Top 5 relevant chunks (context)
│
├── Sub-step 5.3: LLM Query
│   ├── API: Anthropic Claude 3.7 Sonnet
│   ├── Input: Field name, question, context chunks
│   ├── Parameters:
│   │   ├── max_tokens: 350
│   │   ├── temperature: 0 (deterministic)
│   │   └── model: claude-3-7-sonnet-20250219
│   ├── Retry Logic:
│   │   ├── RateLimitError: Exponential backoff (2^attempt seconds)
│   │   └── Other errors: 1 second delay, 3 attempts
│   ├── Rate Limiting: 2 second delay between fields
│   └── Output: Extracted value or "Not found"
│
└── Sub-step 5.4: Fallback Extraction
    ├── Trigger: If LLM returns "Not found" or empty
    ├── Methods: Regex pattern matching
    ├── Fields with fallbacks:
    │   ├── Inception Year
    │   ├── Suitability Requirements
    │   ├── Total Return
    │   ├── Annualized Distribution Rate
    │   ├── Liquidity
    │   └── Sponsor
    └── Output: Fallback value or expanded context retry

Step 6: Result Aggregation
├── Input: All field extraction results
├── Process: Format as dictionary
└── Output: {field_name: {"answer": value}}
```

**Extraction Fields (13 total):**
1. Fund Name
2. Sponsor
3. Inception Year
4. Total Return
5. Annualized Distribution Rate
6. Net Asset Value
7. Management Fee
8. Incentive Fee
9. Sector Allocation
10. Asset Allocation
11. Suitability Requirements
12. Minimum Investment
13. Liquidity

#### 3.2 Fallback Extraction Functions

**Pattern Matching Strategies:**
- `extract_inception_year`: Regex patterns for date extraction
- `extract_suitability_requirements`: Keyword-based block extraction
- `extract_total_return`: Percentage pattern matching
- `extract_distribution_rate`: NAV and distribution calculation
- `extract_liquidity`: Repurchase percentage extraction
- `extract_sponsor`: Entity name pattern matching

### 4. Celery Task Architecture

#### 4.1 Task: `run_extraction_task`

**Signature:**
```python
@shared_task
def run_extraction_task(pdf_upload_id: int, admin_email: str) -> bool
```

**Execution Flow:**
```
1. Load PDFUpload by ID
   ├── Error: PDFUpload.DoesNotExist → Task fails

2. Execute ML Extraction
   ├── Call: extract_fields_from_pdf(pdf_upload.pdf_file.path)
   ├── Output: Dictionary of {field_name: {answer: value}}

3. Extract/Create Fund
   ├── Get fund name from extracted data
   ├── Logic: Handle dict or string format
   ├── Action: Fund.objects.get_or_create(name=fund_name)
   └── Update: pdf_upload.fund = fund

4. Save Extracted Fields
   ├── Loop: For each field in extracted data
   ├── Extract value (handle dict/string)
   ├── Action: ExtractedField.objects.update_or_create(...)
   └── Result: All fields saved/updated

5. Send Email Notification
   ├── Condition: admin_email and DEFAULT_FROM_EMAIL configured
   ├── Action: send_mail(...)
   ├── Subject: "Extraction Complete"
   └── Error Handling: Print exception, don't fail task

6. Return Success
   └── Return: True
```

**Error Handling:**
- Database errors propagate to Celery
- Email failures are caught and logged
- ML extraction errors fail the task

### 5. Signal Handlers

#### 5.1 Signal: `post_save` on PDFUpload

**Handler: `run_extraction_on_pdf_upload`**

**Logic:**
```python
@receiver(post_save, sender=PDFUpload)
def run_extraction_on_pdf_upload(sender, instance, created, **kwargs):
    if created:  # Only trigger on new uploads
        admin_email = "mayursk2000@gmail.com"  # Hardcoded (should use settings)
        run_extraction_task.delay(instance.id, admin_email)
```

**Note:** Currently uses hardcoded email. Should be configured via settings.

### 6. URL Routing Structure

```
Root URL (fundapp/urls.py)
│
├── /admin/ → Django Admin Interface
│
└── / → Include('funds.urls')
    │
    ├── Authentication
    │   ├── /login/ → LoginView
    │   └── /logout/ → LogoutView
    │
    ├── Upload & Processing
    │   ├── /upload/ → pdf_upload_view
    │   ├── /task-status/<task_id>/ → task_status (AJAX)
    │   └── /progress/<task_id>/ → progress_page
    │
    ├── Fund Management
    │   ├── /results/ → fund_summary_table
    │   ├── /fund/<fund_id>/ → fund_details
    │   ├── /fund/<fund_id>/re-extract/ → re_extract_fund (POST)
    │   └── /fund/<fund_id>/delete/ → delete_fund (POST)
    │
    └── Navigation
        ├── / → home
        ├── /dashboard/ → dashboard
        ├── /portfolio/ → portfolio
        ├── /top-funds/ → top_funds
        ├── /documents/ → documents
        ├── /clients/ → clients
        └── /settings/ → settings
```

### 7. Form Layer

#### 7.1 PDFUploadForm
```python
class PDFUploadForm(forms.ModelForm):
    class Meta:
        model = PDFUpload
        fields = ['pdf_file']  # Only PDF file field exposed
```

**Validation:**
- File extension validation (Django default)
- File size limits (Django default, can be configured)
- Required field validation

### 8. Configuration Management

#### 8.1 Environment Variables (.env)
```env
# Required
ANTHROPIC_API_KEY=xxx

# Optional (with defaults)
SECRET_KEY=xxx
DEBUG=True
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=xxx
EMAIL_HOST_PASSWORD=xxx
DEFAULT_FROM_EMAIL=xxx
```

#### 8.2 Django Settings (fundapp/settings.py)

**Key Configurations:**
- **Database**: SQLite3 (development)
- **Celery**: Redis broker/backend on localhost:6379
- **Static Files**: Collected to `staticfiles/`
- **Authentication**: Django built-in with custom URLs
- **Middleware**: Standard Django security stack

---

## Data Flow

### 1. PDF Upload & Extraction Flow

```
┌─────────────┐
│ User Upload │
│   PDF File  │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│  pdf_upload_view()  │
│  • Validate form    │
│  • Save PDFUpload   │
└──────┬──────────────┘
       │
       │ post_save signal
       ▼
┌─────────────────────┐
│  Signal Handler     │
│  (signals.py)       │
└──────┬──────────────┘
       │
       │ Celery task.delay()
       ▼
┌─────────────────────┐
│  Redis Queue        │
└──────┬──────────────┘
       │
       │ Worker picks up
       ▼
┌─────────────────────┐
│  Celery Worker      │
│  run_extraction_task│
└──────┬──────────────┘
       │
       │ Call ML extractor
       ▼
┌─────────────────────┐
│  extract_fields_    │
│  from_pdf()         │
│  • PDF → Text       │
│  • Chunk            │
│  • Embed            │
│  • Search           │
│  • Extract (LLM)    │
└──────┬──────────────┘
       │
       │ Return dict
       ▼
┌─────────────────────┐
│  Save to Database   │
│  • Create/Update    │
│    Fund             │
│  • Create/Update    │
│    ExtractedField   │
│  • Link PDFUpload   │
└──────┬──────────────┘
       │
       │ Send email
       ▼
┌─────────────────────┐
│  Email Notification │
│  (if configured)    │
└─────────────────────┘
```

### 2. Fund View Flow

```
┌─────────────┐
│ User Request│
│ /fund/<id>/ │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│  fund_details()     │
│  • Load Fund        │
│  • Load Extracted   │
│    Fields           │
│  • Parse Allocations│
│  • Prepare Cards    │
│  • Build Context    │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  Render Template    │
│  fund_details.html  │
│  • Display Cards    │
│  • Show Charts      │
│  • List Extra Fields│
└─────────────────────┘
```

### 3. Task Status Polling Flow

```
┌─────────────┐
│ Progress    │
│ Page (JS)   │
└──────┬──────┘
       │
       │ AJAX Poll
       │ Every 2s
       ▼
┌─────────────────────┐
│  task_status()      │
│  • Get AsyncResult  │
│  • Check state      │
│  • Return JSON      │
└──────┬──────────────┘
       │
       │ {state: "PENDING"/"SUCCESS"/"FAILURE"}
       ▼
┌─────────────────────┐
│  Update UI          │
│  • Show progress    │
│  • Redirect if done │
└─────────────────────┘
```

---

## Database Schema

### Entity Relationship Diagram

```
┌─────────────────┐
│      User       │
│  (Django Auth)  │
├─────────────────┤
│ PK id           │
│    username     │
│    email        │
│    password     │
└────────┬────────┘
         │
         │ 1
         │
         │ N
┌────────▼─────────────────┐
│   ExtractedField         │
├──────────────────────────┤
│ PK id                    │
│ FK fund_id → Fund        │
│ FK confirmed_by → User   │
│    field_name            │
│    value                 │
│    confirmed             │
│    last_edited           │
└────────┬─────────────────┘
         │
         │ N
         │
         │ 1
┌────────▼─────────┐
│      Fund        │
├──────────────────┤
│ PK id            │
│    name          │
│    sponsor       │
│    inception_year│
└────────┬─────────┘
         │
         │ 1
         │
         │ N
┌────────▼─────────┐
│   PDFUpload      │
├──────────────────┤
│ PK id            │
│ FK fund_id → Fund│
│    pdf_file      │
│    uploaded_at   │
└──────────────────┘
```

### Indexes (Implicit)
- Primary keys: All tables have auto-indexed PKs
- Foreign keys: Django creates indexes automatically
- Search fields: `name`, `sponsor` on Fund (via admin)

---

## Component Details

### 1. ML Extractor Module (`ml_extractor.py`)

**Dependencies:**
- `fitz` (PyMuPDF): PDF processing
- `SentenceTransformer`: Text embeddings
- `faiss`: Vector search
- `anthropic`: LLM API
- `langchain`: Text splitting
- `re`: Regex patterns

**Key Functions:**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `extract_fields_from_pdf` | Main extraction pipeline | `pdf_path: str` | `dict[str, dict]` |
| `extract_inception_year` | Fallback for inception year | `text: str` | `Optional[str]` |
| `extract_suitability_requirements` | Fallback for suitability | `text: str` | `Optional[str]` |
| `extract_total_return` | Fallback for total return | `text: str` | `Optional[str]` |
| `extract_distribution_rate` | Fallback for distribution rate | `text: str` | `Optional[str]` |
| `extract_liquidity` | Fallback for liquidity | `text: str` | `Optional[str]` |
| `extract_sponsor` | Fallback for sponsor | `text: str` | `Optional[str]` |

**Configuration:**
- Chunk size: 1200 characters
- Chunk overlap: 80 characters
- Embedding model: `all-MiniLM-L6-v2` (384 dimensions)
- FAISS index: L2 distance (Euclidean)
- Search k: 7 chunks (reduced to 5 for context)
- LLM model: `claude-3-7-sonnet-20250219`
- Max tokens: 350 per field
- Temperature: 0 (deterministic)
- Rate limit delay: 2 seconds between fields

### 2. Task Module (`tasks.py`)

**Celery Configuration:**
- Broker: `redis://localhost:6379/0`
- Backend: `redis://localhost:6379/0`
- Worker pool: `solo` (Windows compatibility)

**Task Details:**
- Task name: `run_extraction_task`
- Decorator: `@shared_task`
- Arguments: `pdf_upload_id`, `admin_email`
- Return type: `bool`

**Error Handling:**
- Database errors: Propagate to Celery (task fails)
- Email errors: Caught and logged, don't fail task
- ML errors: Propagate to Celery (task fails)

### 3. Views Module (`views.py`)

**View Categories:**

**Upload & Processing:**
- `pdf_upload_view`: Handles GET/POST for PDF upload
- `task_status`: AJAX endpoint returning JSON
- `progress_page`: Progress page renderer

**Fund Management:**
- `fund_details`: Main fund detail page with charts
- `fund_summary_table`: Tabular fund comparison
- `re_extract_fund`: POST-only re-extraction endpoint
- `delete_fund`: POST-only deletion endpoint

**Helper Functions:**
- `parse_allocation`: Parses allocation strings into dict
- `sort_and_label_allocation`: Sorts and formats for charts

**Authentication:**
- Most views protected with `@login_required`
- Home page is public
- Login/logout use Django built-in views

### 4. Models Module (`models.py`)

**Model Classes:**

**Fund:**
- Purpose: Represents a fund entity
- Fields: name, sponsor, inception_year
- Methods: `__str__` (returns name)

**PDFUpload:**
- Purpose: Tracks uploaded PDF files
- Fields: fund (nullable), pdf_file, uploaded_at
- Relationships: Many-to-One with Fund

**ExtractedField:**
- Purpose: Stores extracted field values
- Fields: fund, field_name, value, confirmed, confirmed_by, last_edited
- Relationships: Many-to-One with Fund and User
- Methods: `__str__` (returns "{fund.name} - {field_name}")

### 5. Forms Module (`forms.py`)

**PDFUploadForm:**
- Base: `forms.ModelForm`
- Model: `PDFUpload`
- Fields: `['pdf_file']` only
- Purpose: Simplified upload form

### 6. Signals Module (`signals.py`)

**Signal Handlers:**

**`run_extraction_on_pdf_upload`:**
- Signal: `post_save` on `PDFUpload`
- Condition: Only on `created=True`
- Action: Trigger `run_extraction_task.delay()`
- Registered: In `apps.py` `ready()` method

---

## External Integrations

### 1. Anthropic Claude API

**Integration Points:**
- Module: `ml_extractor.py`
- Function: `get_llm_answer()`
- API Client: `anthropic.Anthropic`

**Configuration:**
- API Key: From `ANTHROPIC_API_KEY` env var
- Model: `claude-3-7-sonnet-20250219`
- Max Tokens: 350
- Temperature: 0

**Rate Limiting:**
- Delay: 2 seconds between field extractions
- Retry: Exponential backoff on `RateLimitError`
- Max Retries: 3 attempts per field

**Error Handling:**
- RateLimitError: Exponential backoff (2^attempt seconds)
- Other errors: 1 second delay, 3 attempts
- Final failure: Exception propagates

### 2. SMTP Email Server

**Integration Points:**
- Module: `tasks.py`
- Function: `send_mail()` (Django)

**Configuration:**
- Backend: `django.core.mail.backends.smtp.EmailBackend`
- Host: `EMAIL_HOST` env var (default: `smtp.gmail.com`)
- Port: `EMAIL_PORT` env var (default: `587`)
- TLS: `EMAIL_USE_TLS` env var (default: `True`)
- Credentials: `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`
- From: `DEFAULT_FROM_EMAIL`

**Error Handling:**
- Email failures caught and logged
- Task continues even if email fails

### 3. Redis Server

**Usage:**
- Celery message broker
- Celery result backend
- Connection: `redis://localhost:6379/0`

**Requirements:**
- Must be running for Celery to work
- Used for task queuing and result storage

---

## Deployment Architecture

### Development Setup

```
┌─────────────────┐
│  Django Dev     │
│  runserver      │
│  :8000          │
└────────┬────────┘
         │
┌────────▼────────┐
│  SQLite DB      │
│  db.sqlite3     │
└─────────────────┘

┌─────────────────┐
│  Celery Worker  │
│  (solo pool)    │
└────────┬────────┘
         │
┌────────▼────────┐
│  Redis Server   │
│  localhost:6379 │
└─────────────────┘
```

### Production Recommendations

```
┌─────────────────────────────────────────┐
│         Load Balancer / Nginx           │
│         (Reverse Proxy)                 │
└─────────────────┬───────────────────────┘
                  │
      ┌───────────┼───────────┐
      │           │           │
┌─────▼─────┐ ┌──▼─────┐ ┌───▼──────┐
│ Gunicorn  │ │Gunicorn│ │ Gunicorn │
│ Worker 1  │ │Worker 2│ │ Worker N │
└─────┬─────┘ └──┬─────┘ └───┬──────┘
      │           │           │
      └───────────┼───────────┘
                  │
        ┌─────────▼─────────┐
        │   PostgreSQL      │
        │   (Production DB) │
        └───────────────────┘

┌─────────────────────────────────────────┐
│         Celery Workers                  │
│  (Multiple workers for scalability)     │
└──────────────┬──────────────────────────┘
               │
      ┌────────▼────────┐
      │  Redis Cluster  │
      │  (Production)   │
      └─────────────────┘

┌─────────────────────────────────────────┐
│         File Storage                    │
│  • S3 / Azure Blob / GCS                │
│  • Or mounted volume                    │
└─────────────────────────────────────────┘
```

### Production Checklist

**Database:**
- [ ] Migrate from SQLite to PostgreSQL/MySQL
- [ ] Configure connection pooling
- [ ] Set up database backups

**Static Files:**
- [ ] Configure `STATIC_ROOT` and `STATIC_URL`
- [ ] Use CDN or object storage
- [ ] Run `collectstatic` in deployment

**Media Files:**
- [ ] Configure `MEDIA_ROOT` and `MEDIA_URL`
- [ ] Use object storage (S3, etc.)
- [ ] Configure file upload limits

**Security:**
- [ ] Set `DEBUG=False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use secure `SECRET_KEY`
- [ ] Enable HTTPS
- [ ] Configure CORS if needed
- [ ] Set up rate limiting

**Celery:**
- [ ] Use multiple workers
- [ ] Configure Redis persistence
- [ ] Set up monitoring (Flower)
- [ ] Configure task timeouts

**Environment:**
- [ ] Use environment variables for secrets
- [ ] Remove hardcoded values (email)
- [ ] Configure logging
- [ ] Set up error tracking (Sentry)

**Scaling:**
- [ ] Horizontal scaling for Django workers
- [ ] Celery worker scaling
- [ ] Database read replicas if needed
- [ ] Cache layer (Redis)

---

## Performance Considerations

### Bottlenecks

1. **PDF Extraction:**
   - Large PDFs increase processing time
   - Chunking and embedding generation
   - Multiple LLM API calls (13 fields × delay)

2. **LLM API Calls:**
   - Rate limits (2s delay between fields)
   - Sequential processing per field
   - Total time: ~26 seconds minimum (13 fields × 2s)

3. **Database:**
   - SQLite not suitable for production
   - No connection pooling in SQLite
   - Limited concurrency

### Optimization Opportunities

1. **Parallel Field Extraction:**
   - Extract multiple fields concurrently
   - Use Celery task groups
   - Reduce total extraction time

2. **Caching:**
   - Cache embeddings for unchanged PDFs
   - Cache FAISS indices
   - Redis caching for frequently accessed funds

3. **Batch Processing:**
   - Process multiple PDFs in parallel
   - Queue management for priority

4. **Database Optimization:**
   - Add indexes on frequently queried fields
   - Use select_related/prefetch_related in views
   - Database connection pooling

---

## Security Considerations

### Current Security Measures

1. **Authentication:**
   - Django built-in authentication
   - Session-based authentication
   - Password hashing (Django default)

2. **Authorization:**
   - `@login_required` decorator
   - CSRF protection (Django middleware)

3. **File Upload:**
   - Django form validation
   - File extension validation

### Security Recommendations

1. **File Upload Security:**
   - Validate file types (not just extensions)
   - Scan for malware
   - Limit file sizes
   - Store uploads outside web root

2. **API Security:**
   - Rate limiting on API endpoints
   - API key rotation for Anthropic
   - Encrypt sensitive data in transit

3. **Database Security:**
   - Use parameterized queries (Django ORM does this)
   - Database backups encryption
   - Connection encryption (SSL)

4. **Environment Security:**
   - Never commit `.env` files
   - Use secret management service
   - Rotate secrets regularly

---

## Testing Strategy

### Current State
- Basic test structure exists (`funds/tests.py`)
- No test implementation found

### Recommended Tests

1. **Unit Tests:**
   - Model methods
   - Form validation
   - Helper functions (`parse_allocation`, etc.)
   - Fallback extraction functions

2. **Integration Tests:**
   - View responses
   - URL routing
   - Database operations
   - Signal handlers

3. **Task Tests:**
   - Celery task execution
   - Error handling
   - Email sending

4. **ML Extractor Tests:**
   - PDF parsing
   - Chunking logic
   - Embedding generation
   - LLM integration (mock)

---

## Monitoring & Logging

### Recommended Monitoring

1. **Application Metrics:**
   - Request/response times
   - Error rates
   - Task queue length
   - Task completion times

2. **System Metrics:**
   - CPU/Memory usage
   - Database connection pool
   - Redis memory usage
   - Disk space (PDF storage)

3. **Business Metrics:**
   - PDFs processed per day
   - Extraction success rate
   - Average extraction time
   - User activity

### Logging Recommendations

1. **Structured Logging:**
   - Use Python `logging` module
   - Structured format (JSON)
   - Different log levels per environment

2. **Log Aggregation:**
   - Centralized logging service
   - Log retention policies
   - Searchable logs

---

## Future Enhancements

### Potential Improvements

1. **Multi-User Support:**
   - User-specific fund portfolios
   - Permission-based access
   - Sharing capabilities

2. **Advanced Extraction:**
   - Custom field definitions
   - Multi-document comparison
   - Historical tracking

3. **UI/UX:**
   - Real-time updates (WebSockets)
   - Better visualization
   - Export capabilities (CSV, Excel)

4. **Performance:**
   - Parallel field extraction
   - Caching layer
   - Background job prioritization

5. **Analytics:**
   - Fund comparison tools
   - Trend analysis
   - Reporting dashboard

---

## Conclusion

Aletheia is a well-structured Django application leveraging modern AI technologies for document processing. The architecture follows Django best practices with a clear separation of concerns. The RAG-based extraction pipeline provides robust field extraction with fallback mechanisms.

Key strengths:
- Clean MVT architecture
- Asynchronous task processing
- Robust error handling
- Modular component design

Areas for improvement:
- Production database migration
- Enhanced security measures
- Comprehensive testing
- Performance optimizations
- Production deployment configuration

This document serves as a comprehensive reference for understanding, maintaining, and extending the Aletheia system.

