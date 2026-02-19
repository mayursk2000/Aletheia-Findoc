# Aletheia - System Architecture Diagrams

This document contains visual representations of the Aletheia system architecture.

## 1. High-Level System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                            CLIENT LAYER                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   Web        │  │   Mobile     │  │   API        │             │
│  │   Browser    │  │   App        │  │   Clients    │             │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘             │
└─────────┼──────────────────┼──────────────────┼─────────────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │ HTTP/HTTPS
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                       PRESENTATION LAYER                             │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Django Web Server                         │  │
│  │  ┌────────────────────────────────────────────────────────┐  │  │
│  │  │              URL Routing Layer                         │  │  │
│  │  │  • fundapp/urls.py (Root)                             │  │  │
│  │  │  • funds/urls.py (App)                                │  │  │
│  │  └────────────────┬───────────────────────────────────────┘  │  │
│  │                   │                                           │  │
│  │  ┌────────────────▼───────────────────────────────────────┐  │  │
│  │  │              View Layer (MVC)                          │  │  │
│  │  │  • Authentication & Authorization                      │  │  │
│  │  │  • Request Processing                                  │  │  │
│  │  │  • Business Logic                                      │  │  │
│  │  │  • Response Rendering                                  │  │  │
│  │  └────────────────┬───────────────────────────────────────┘  │  │
│  │                   │                                           │  │
│  │  ┌────────────────▼───────────────────────────────────────┐  │  │
│  │  │              Template Layer                            │  │  │
│  │  │  • HTML Templates                                      │  │  │
│  │  │  • Template Rendering                                  │  │  │
│  │  └────────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│                         APPLICATION LAYER                            │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Business Logic                            │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │  │
│  │  │   Forms      │  │   Models     │  │   Signals    │      │  │
│  │  │   Layer      │  │   Layer      │  │   Layer      │      │  │
│  │  └──────────────┘  └──────┬───────┘  └──────┬───────┘      │  │
│  └────────────────────────────┼──────────────────┼──────────────┘  │
│                               │                  │                  │
│                               │                  │                  │
│  ┌────────────────────────────▼──────────────────▼──────────────┐  │
│  │                    Django ORM                                │  │
│  └────────────────────────────┬─────────────────────────────────┘  │
└───────────────────────────────┼────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│                           DATA LAYER                                 │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    SQLite Database                           │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │  │
│  │  │   funds_fund │  │ funds_pdf    │  │ funds_extract│      │  │
│  │  │              │  │   upload     │  │   ed_field   │      │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │  │
│  │  ┌──────────────┐                                          │  │
│  │  │   auth_user  │                                          │  │
│  │  └──────────────┘                                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│                      ASYNCHRONOUS PROCESSING LAYER                   │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Celery Task Queue                         │  │
│  │  ┌────────────────────────────────────────────────────────┐  │  │
│  │  │              Celery Worker Processes                   │  │  │
│  │  │  • Task Execution                                      │  │  │
│  │  │  • Error Handling                                      │  │  │
│  │  │  • Result Tracking                                     │  │  │
│  │  └────────────────┬───────────────────────────────────────┘  │  │
│  │                   │                                           │  │
│  │  ┌────────────────▼───────────────────────────────────────┐  │  │
│  │  │              ML Extraction Pipeline                    │  │  │
│  │  │  • PDF Processing                                      │  │  │
│  │  │  • Text Chunking                                       │  │  │
│  │  │  • Embedding Generation                                │  │  │
│  │  │  • Vector Search (FAISS)                               │  │  │
│  │  │  • LLM Extraction (Claude)                             │  │  │
│  │  │  • Fallback Extraction                                 │  │  │
│  │  └────────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│                      INFRASTRUCTURE LAYER                            │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │  │
│  │  │    Redis     │  │ File Storage │  │   Email      │      │  │
│  │  │   Broker     │  │    (PDFs)    │  │   Server     │      │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SERVICES LAYER                         │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  ┌──────────────┐  ┌──────────────┐                        │  │
│  │  │  Anthropic   │  │  SMTP        │                        │  │
│  │  │  Claude API  │  │  Server      │                        │  │
│  │  └──────────────┘  └──────────────┘                        │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

## 2. Detailed Component Interaction Flow

### PDF Upload & Extraction Process

```
┌──────────┐
│   User   │
└────┬─────┘
     │
     │ 1. POST /upload/
     │    {pdf_file: <file>}
     ▼
┌─────────────────────────────┐
│   pdf_upload_view()         │
│   • Validate form           │
│   • Create PDFUpload        │
└────┬────────────────────────┘
     │
     │ 2. Save PDFUpload
     ▼
┌─────────────────────────────┐
│   Database (SQLite)         │
│   • Insert PDFUpload record │
└────┬────────────────────────┘
     │
     │ 3. post_save signal triggered
     ▼
┌─────────────────────────────┐
│   Signal Handler            │
│   (signals.py)              │
│   • Detect new upload       │
└────┬────────────────────────┘
     │
     │ 4. run_extraction_task.delay()
     ▼
┌─────────────────────────────┐
│   Redis Queue               │
│   • Task queued             │
│   • Task ID generated       │
└────┬────────────────────────┘
     │
     │ 5. Return task_id to view
     ▼
┌─────────────────────────────┐
│   Response to User          │
│   • Redirect to progress    │
│   • task_id in URL          │
└─────────────────────────────┘

     │ 6. Celery worker picks up task
     ▼
┌─────────────────────────────┐
│   Celery Worker             │
│   run_extraction_task()     │
└────┬────────────────────────┘
     │
     │ 7. Load PDFUpload
     ▼
┌─────────────────────────────┐
│   extract_fields_from_pdf() │
│   (ml_extractor.py)         │
└────┬────────────────────────┘
     │
     │ 8. PDF → Text
     ▼
┌─────────────────────────────┐
│   PyMuPDF (fitz)            │
│   • Extract text from PDF   │
└────┬────────────────────────┘
     │
     │ 9. Text Chunking
     ▼
┌─────────────────────────────┐
│   LangChain                 │
│   RecursiveTextSplitter     │
│   • Split into chunks       │
└────┬────────────────────────┘
     │
     │ 10. Generate Embeddings
     ▼
┌─────────────────────────────┐
│   SentenceTransformer       │
│   all-MiniLM-L6-v2          │
│   • Create embeddings       │
└────┬────────────────────────┘
     │
     │ 11. Create FAISS Index
     ▼
┌─────────────────────────────┐
│   FAISS IndexFlatL2         │
│   • Vector similarity index │
└────┬────────────────────────┘
     │
     │ 12. For each field (13 fields)
     │     Loop:
     │     - Semantic search
     │     - LLM extraction
     │     - Fallback if needed
     ▼
┌─────────────────────────────┐
│   Anthropic Claude API      │
│   • Field extraction        │
│   • Rate limited (2s delay) │
└────┬────────────────────────┘
     │
     │ 13. Return extracted fields
     ▼
┌─────────────────────────────┐
│   Save to Database          │
│   • Create/Update Fund      │
│   • Create/Update           │
│     ExtractedField records  │
│   • Link PDFUpload to Fund  │
└────┬────────────────────────┘
     │
     │ 14. Send email notification
     ▼
┌─────────────────────────────┐
│   SMTP Email Server         │
│   • Send completion email   │
└─────────────────────────────┘
     │
     │ 15. Task completes
     ▼
┌─────────────────────────────┐
│   User polls task_status    │
│   • GET /task-status/<id>/  │
│   • Returns SUCCESS state   │
└─────────────────────────────┘
     │
     │ 16. Redirect to results
     ▼
┌─────────────────────────────┐
│   Fund Details Page         │
│   • Display extracted data  │
│   • Show charts             │
└─────────────────────────────┘
```

## 3. Data Flow Diagram

### Fund View Data Flow

```
┌──────────┐
│   User   │
│  Browser │
└────┬─────┘
     │
     │ GET /fund/<fund_id>/
     ▼
┌─────────────────────────────┐
│   fund_details() view       │
└────┬────────────────────────┘
     │
     │ Load Fund
     ├─────────────────┐
     │                 │
     ▼                 ▼
┌──────────┐    ┌──────────────┐
│   Fund   │    │ ExtractedField│
│  Model   │    │    Model      │
└────┬─────┘    └──────┬───────┘
     │                 │
     │                 │ Query all fields
     │                 │ Filter by fund
     │                 │
     └─────────┬───────┘
               │
               ▼
┌─────────────────────────────┐
│   Build Context Dictionary  │
│   • fund object             │
│   • extracted fields dict   │
│   • parse allocations       │
│   • prepare cards           │
│   • format chart data       │
└────┬────────────────────────┘
     │
     │ Render template
     ▼
┌─────────────────────────────┐
│   fund_details.html         │
│   • Display fund info       │
│   • Show metric cards       │
│   • Render charts           │
│   • List extra fields       │
└─────────────────────────────┘
     │
     │ HTML Response
     ▼
┌──────────┐
│   User   │
│  Browser │
└──────────┘
```

## 4. Database Entity Relationship Diagram

```
┌──────────────────────────────────────────────────────┐
│                      User                            │
│                  (auth_user)                         │
│  ┌──────────────────────────────────────────────┐   │
│  │ PK: id                                        │   │
│  │     username                                  │   │
│  │     email                                     │   │
│  │     password (hashed)                         │   │
│  │     first_name                                │   │
│  │     last_name                                 │   │
│  │     is_active                                 │   │
│  │     is_staff                                  │   │
│  │     date_joined                               │   │
│  └──────────────────────────────────────────────┘   │
└────────────────────┬─────────────────────────────────┘
                     │
                     │ 1
                     │
                     │ N (confirmed_by)
                     │
┌────────────────────▼─────────────────────────────────┐
│              ExtractedField                          │
│            (funds_extractedfield)                    │
│  ┌──────────────────────────────────────────────┐   │
│  │ PK: id                                        │   │
│  │ FK: fund_id ──────────────────────────────┐  │   │
│  │ FK: confirmed_by_id (nullable)            │  │   │
│  │     field_name                            │  │   │
│  │     value (TextField)                     │  │   │
│  │     confirmed (Boolean, default=False)    │  │   │
│  │     last_edited (DateTime, auto_now)      │  │   │
│  └──────────────────────────────────────────────┘   │
└────────────────────┬─────────────────────────────────┘
                     │
                     │ N
                     │
                     │ 1 (fund)
                     │
┌────────────────────▼─────────────────────────────────┐
│                    Fund                              │
│                 (funds_fund)                         │
│  ┌──────────────────────────────────────────────┐   │
│  │ PK: id                                        │   │
│  │     name (CharField, max_length=255)         │   │
│  │     sponsor (CharField, max_length=255)      │   │
│  │     inception_year (CharField, max_length=4) │   │
│  └──────────────────────────────────────────────┘   │
└────────────────────┬─────────────────────────────────┘
                     │
                     │ 1
                     │
                     │ N (fund)
                     │
┌────────────────────▼─────────────────────────────────┐
│                  PDFUpload                           │
│               (funds_pdfupload)                      │
│  ┌──────────────────────────────────────────────┐   │
│  │ PK: id                                        │   │
│  │ FK: fund_id (nullable) ──────────────────────┘  │
│  │     pdf_file (FileField, upload_to='pdfs/')  │   │
│  │     uploaded_at (DateTime, auto_now_add)     │   │
│  └──────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────┘

Relationships:
- Fund 1:N PDFUpload (one fund can have multiple uploads)
- Fund 1:N ExtractedField (one fund has many extracted fields)
- User 1:N ExtractedField (one user can confirm many fields)
```

## 5. ML Extraction Pipeline Flow

```
                    ┌─────────────┐
                    │  PDF File   │
                    │   (Input)   │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  PyMuPDF    │
                    │  (fitz)     │
                    │ Extract Text│
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Full Text   │
                    │  Document   │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  LangChain  │
                    │  Text       │
                    │  Splitter   │
                    │ Chunk Size: │
                    │    1200     │
                    │ Overlap: 80 │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Chunks    │
                    │  [chunk1,   │
                    │   chunk2,   │
                    │   ...]      │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Sentence    │
                    │ Transformer │
                    │ all-MiniLM- │
                    │  L6-v2      │
                    │ Generate    │
                    │ Embeddings  │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Embeddings  │
                    │  Matrix     │
                    │ (n × 384)   │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  FAISS      │
                    │   Index     │
                    │ IndexFlatL2 │
                    │ (L2 Distance)│
                    └──────┬──────┘
                           │
                           │
        ┌──────────────────┴──────────────────┐
        │                                     │
        │   For Each Field (13 fields)        │
        │                                     │
        ▼                                     ▼
┌─────────────────┐                  ┌─────────────────┐
│  Field Question │                  │  Query Embedding│
│  Embedding      │                  │  Generation     │
└────────┬────────┘                  └────────┬────────┘
         │                                    │
         └──────────────┬─────────────────────┘
                        │
                        ▼
                ┌───────────────┐
                │ Semantic      │
                │ Search        │
                │ k=7 chunks    │
                │ (Top 5 used)  │
                └───────┬───────┘
                        │
                        ▼
                ┌───────────────┐
                │ Build Context │
                │ from Chunks   │
                └───────┬───────┘
                        │
                        ▼
                ┌───────────────┐
                │ Anthropic     │
                │ Claude API    │
                │ Extract Value │
                │ Rate Limited  │
                │ (2s delay)    │
                └───────┬───────┘
                        │
                        │ Not Found?
                        ├─────────┐
                        │         │
                        ▼         ▼
                ┌──────────┐  ┌───────────┐
                │  Value   │  │ Fallback  │
                │ Extracted│  │ Extraction│
                │          │  │ (Regex)   │
                └────┬─────┘  └─────┬─────┘
                     │              │
                     └──────┬───────┘
                            │
                            ▼
                    ┌─────────────┐
                    │ Field Value │
                    │ Collected   │
                    └──────┬──────┘
                           │
                           │ Repeat for all 13 fields
                           │
                           ▼
                    ┌─────────────┐
                    │  Results    │
                    │ Dictionary  │
                    │ {field:     │
                    │  {answer:   │
                    │   value}}   │
                    └─────────────┘
```

## 6. Celery Task Execution Flow

```
┌─────────────────────────────────────────────────────────┐
│                  Django Application                      │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Signal: post_save on PDFUpload                  │  │
│  │  or View: pdf_upload_view()                      │  │
│  └────────────────────┬─────────────────────────────┘  │
│                       │                                 │
│                       │ run_extraction_task.delay()     │
│                       ▼                                 │
└───────────────────────┼─────────────────────────────────┘
                        │
                        │ Task Serialized
                        ▼
┌─────────────────────────────────────────────────────────┐
│                    Redis Broker                          │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Task Queue:                                      │  │
│  │  • Task ID generated                             │  │
│  │  • Task data serialized                          │  │
│  │  • Task state: PENDING                           │  │
│  └────────────────────┬─────────────────────────────┘  │
└───────────────────────┼─────────────────────────────────┘
                        │
                        │ Worker picks up task
                        ▼
┌─────────────────────────────────────────────────────────┐
│                  Celery Worker                           │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  run_extraction_task()                           │  │
│  │  1. Load PDFUpload by ID                         │  │
│  │  2. Call extract_fields_from_pdf()               │  │
│  │  3. Extract/Create Fund                          │  │
│  │  4. Save ExtractedFields                         │  │
│  │  5. Send email (optional)                        │  │
│  │  6. Return True                                  │  │
│  └────────────────────┬─────────────────────────────┘  │
│                       │                                 │
│                       │ Update task state               │
│                       ▼                                 │
└───────────────────────┼─────────────────────────────────┘
                        │
                        │ Result stored
                        ▼
┌─────────────────────────────────────────────────────────┐
│                Redis Result Backend                      │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Task Result:                                    │  │
│  │  • Task ID                                       │  │
│  │  • State: SUCCESS/FAILURE                        │  │
│  │  • Result data                                   │  │
│  │  • Traceback (if failed)                         │  │
│  └────────────────────┬─────────────────────────────┘  │
└───────────────────────┼─────────────────────────────────┘
                        │
                        │ Polled by client
                        ▼
┌─────────────────────────────────────────────────────────┐
│              Django View: task_status()                  │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  • Get AsyncResult(task_id)                      │  │
│  │  • Check result.state                            │  │
│  │  • Return JSON: {state: "SUCCESS"}               │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 7. Deployment Architecture (Production)

```
                    ┌──────────────────┐
                    │   DNS / CDN      │
                    │  (example.com)   │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Load Balancer   │
                    │     (Nginx)      │
                    │  SSL Termination │
                    └────────┬─────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
    ┌─────────┐        ┌─────────┐       ┌─────────┐
    │Gunicorn │        │Gunicorn │       │Gunicorn │
    │Worker 1 │        │Worker 2 │       │Worker N │
    │:8000    │        │:8000    │       │:8000    │
    └────┬────┘        └────┬────┘       └────┬────┘
         │                  │                  │
         └──────────────────┼──────────────────┘
                            │
                            ▼
                   ┌─────────────────┐
                   │   PostgreSQL    │
                   │  (Primary DB)   │
                   │  Connection     │
                   │     Pool        │
                   └─────────────────┘

    ┌──────────────────────────────────────────────┐
    │         Background Processing                │
    │                                              │
    │  ┌─────────┐  ┌─────────┐  ┌─────────┐     │
    │  │ Celery  │  │ Celery  │  │ Celery  │     │
    │  │ Worker 1│  │ Worker 2│  │ Worker N│     │
    │  └────┬────┘  └────┬────┘  └────┬────┘     │
    │       │            │            │           │
    │       └────────────┼────────────┘           │
    │                    │                        │
    │                    ▼                        │
    │          ┌─────────────────┐                │
    │          │  Redis Cluster  │                │
    │          │  (Broker +      │                │
    │          │   Result Store) │                │
    │          └─────────────────┘                │
    └──────────────────────────────────────────────┘

    ┌──────────────────────────────────────────────┐
    │         Storage Layer                        │
    │                                              │
    │  ┌──────────────┐  ┌──────────────┐         │
    │  │ Object       │  │  Static      │         │
    │  │ Storage      │  │  Files CDN   │         │
    │  │ (S3/GCS/Azure)│ │  (CloudFront)│         │
    │  │ PDF Files    │  │  CSS/JS/Img  │         │
    │  └──────────────┘  └──────────────┘         │
    └──────────────────────────────────────────────┘

    ┌──────────────────────────────────────────────┐
    │         Monitoring & Logging                 │
    │                                              │
    │  ┌──────────────┐  ┌──────────────┐         │
    │  │ Application  │  │  Log         │         │
    │  │ Monitoring   │  │  Aggregation │         │
    │  │ (New Relic/  │  │  (ELK/Splunk)│         │
    │  │  Datadog)    │  │              │         │
    │  └──────────────┘  └──────────────┘         │
    │                                              │
    │  ┌──────────────┐  ┌──────────────┐         │
    │  │  Error       │  │  Celery      │         │
    │  │  Tracking    │  │  Monitoring  │         │
    │  │  (Sentry)    │  │  (Flower)    │         │
    │  └──────────────┘  └──────────────┘         │
    └──────────────────────────────────────────────┘
```

## 8. Authentication & Authorization Flow

```
┌──────────┐
│   User   │
└────┬─────┘
     │
     │ 1. GET /login/
     ▼
┌─────────────────────────────┐
│   LoginView (Django)        │
│   • Display login form      │
└────┬────────────────────────┘
     │
     │ 2. POST /login/
     │    {username, password}
     ▼
┌─────────────────────────────┐
│   Django Authentication     │
│   • Validate credentials    │
│   • Create session          │
│   • Set session cookie      │
└────┬────────────────────────┘
     │
     │ 3. Redirect to /dashboard/
     ▼
┌─────────────────────────────┐
│   @login_required           │
│   Decorator Check           │
│   • Check session           │
│   • Verify user logged in   │
└────┬────────────────────────┘
     │
     │ 4. Allow access
     ▼
┌─────────────────────────────┐
│   Protected View            │
│   • Execute view logic      │
│   • Render template         │
└────┬────────────────────────┘
     │
     │ 5. HTML Response
     ▼
┌──────────┐
│   User   │
│ (Logged) │
└──────────┘

If not authenticated:
     │
     │ Redirect to /login/
     ▼
┌─────────────────────────────┐
│   Login Page                │
│   • Show login form         │
│   • next parameter set      │
└─────────────────────────────┘
```

These diagrams provide a visual representation of the Aletheia system architecture, data flows, and component interactions.

