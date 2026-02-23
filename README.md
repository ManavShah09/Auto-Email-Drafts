# Auto Email Draft Generator

Automatically classify Gmail inbox emails by intent and generate smart draft replies using RAG + Google Gemini.

## Architecture

- **Backend**: Python / FastAPI
- **Frontend**: Vite + React
- **Database**: PostgreSQL on Supabase (with pgvector)
- **LLM**: Google Gemini 2.0 Flash
- **Embeddings**: text-embedding-004 (768 dimensions)

## Quick Start

### 1. Supabase Setup

Create a new Supabase project, then run this SQL in the Supabase SQL Editor to enable the vector extension:

```sql
-- Enable pgvector (run once)
CREATE EXTENSION IF NOT EXISTS vector;
```

> **Note**: The application creates tables automatically on startup via SQLAlchemy. You don't need to create tables manually. However, if you prefer to create them manually, use the SQL below.

<details>
<summary>Manual Table Creation SQL (optional — tables auto-create on startup)</summary>

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS settings (
    id SERIAL PRIMARY KEY,
    gmail_email VARCHAR(255),
    gmail_token_json TEXT,
    gmail_credentials_json TEXT,
    scan_interval_minutes INTEGER DEFAULT 5,
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS intents (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    response_template TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS emails (
    id SERIAL PRIMARY KEY,
    gmail_message_id VARCHAR(255) UNIQUE NOT NULL,
    subject VARCHAR(500),
    sender VARCHAR(255),
    sender_name VARCHAR(255),
    body_text TEXT,
    received_at TIMESTAMP,
    classified_intent_id INTEGER REFERENCES intents(id),
    confidence_score FLOAT,
    draft_generated BOOLEAN DEFAULT FALSE,
    draft_id VARCHAR(255),
    draft_body TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    file_name VARCHAR(255),
    file_type VARCHAR(50),
    embedding vector(768),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```
</details>

### 2. Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable the **Gmail API**
4. Go to **APIs & Services → Credentials → Create Credentials → OAuth client ID**
5. Application type: **Web application**
6. Add authorized redirect URI: `http://localhost:8000/api/gmail/auth/callback`
7. Download the JSON file as `credentials.json`

Also get a **Google Gemini API Key**:
1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Create an API key

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your Supabase DB URL and Google API key

# Create credentials directory
mkdir credentials
# Place credentials.json here (or upload via admin UI)

# Start the server
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## Usage

1. **Configure Intents** — Default intents (Job Recruitment, Document Request, Meeting Request) are seeded automatically
2. **Upload Documents** — Add your resume, skills, or reference docs via the Documents page (supports TXT, PDF, DOCX)
3. **Connect Gmail** — Upload `credentials.json` and connect via the Gmail Settings page
4. **Scan Inbox** — Click "Scan Inbox Now" on the Dashboard or enable the auto-scanner
5. **View Results** — Check the Emails page for classified emails with generated drafts
6. **Test Lab** — Test classification without Gmail using the Test page

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/settings/dashboard` | GET | Dashboard stats |
| `/api/gmail/auth/upload-credentials` | POST | Upload OAuth credentials |
| `/api/gmail/auth/init` | GET | Start OAuth flow |
| `/api/gmail/auth/callback` | GET | OAuth callback |
| `/api/gmail/auth/status` | GET | Gmail connection status |
| `/api/gmail/auth/disconnect` | POST | Disconnect Gmail |
| `/api/emails` | GET | List processed emails |
| `/api/emails/scan` | POST | Trigger inbox scan |
| `/api/intents` | GET/POST | List/Create intents |
| `/api/intents/{id}` | GET/PUT/DELETE | CRUD single intent |
| `/api/documents` | GET/POST | List/Create documents |
| `/api/documents/upload` | POST | Upload file |
| `/api/documents/{id}` | GET/PUT/DELETE | CRUD single document |
| `/api/settings` | GET/PUT | App settings |
| `/api/settings/test-classify` | POST | Test classification |

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SUPABASE_DB_URL` | PostgreSQL connection string from Supabase |
| `GOOGLE_API_KEY` | Google Gemini API key |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated) |
| `SCAN_INTERVAL_MINUTES` | Default scan interval |
