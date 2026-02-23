"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, SessionLocal
from app.models import Intent, Settings as SettingsModel
from app.routers import gmail_auth, emails, intents, documents, settings as settings_router
from app.services.scheduler import start_scheduler


# Default intents to seed on first run
DEFAULT_INTENTS = [
    {
        "name": "Job Recruitment",
        "description": "Emails from recruiters offering job opportunities, internships, or career-related proposals.",
        "response_template": "Express interest in the position. Reference relevant skills and experience from your documents. Ask for more details about the role, team, and next steps.",
    },
    {
        "name": "Document Request",
        "description": "Emails where someone shares documents, files, or resources that were requested or expected.",
        "response_template": "Thank the sender for providing the documents. Acknowledge receipt and mention you will review them. Express gratitude.",
    },
    {
        "name": "Meeting Request",
        "description": "Emails proposing or requesting a meeting, call, or discussion.",
        "response_template": "Confirm availability and express willingness to meet. Ask about preferred time slots if not specified. Mention looking forward to the discussion.",
    },
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — init DB, seed data, start scheduler."""
    # Startup
    init_db()
    _seed_default_intents()
    _start_scheduler_if_active()
    yield
    # Shutdown — nothing to clean up


def _seed_default_intents():
    """Seed default intents if the intents table is empty."""
    db = SessionLocal()
    try:
        if db.query(Intent).count() == 0:
            for intent_data in DEFAULT_INTENTS:
                db.add(Intent(**intent_data))
            db.commit()
            print("Seeded default intents.")
    finally:
        db.close()


def _start_scheduler_if_active():
    """Start the background scanner if settings indicate it should be active."""
    db = SessionLocal()
    try:
        s = db.query(SettingsModel).first()
        if s and s.is_active and s.gmail_token_json:
            start_scheduler(s.scan_interval_minutes)
    finally:
        db.close()


app = FastAPI(
    title="Auto Email Draft Generator",
    description="Automatically classify inbox emails and generate smart draft replies using RAG + LLM.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
origins = [o.strip() for o in settings.cors_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(gmail_auth.router)
app.include_router(emails.router)
app.include_router(intents.router)
app.include_router(documents.router)
app.include_router(settings_router.router)


@app.get("/")
def root():
    return {
        "app": "Auto Email Draft Generator",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
