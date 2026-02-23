"""Settings and test/classify endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Settings as SettingsModel, Email, Document, Intent
from app.schemas import (
    SettingsResponse,
    SettingsUpdate,
    DashboardStats,
    ClassifyRequest,
    ClassifyResponse,
)
from app.services.classifier import classify_email
from app.services.rag_service import search_similar
from app.services.draft_generator import generate_draft
from app.services.scheduler import start_scheduler, stop_scheduler

router = APIRouter(prefix="/api/settings", tags=["Settings"])


def _get_or_create_settings(db: Session) -> SettingsModel:
    s = db.query(SettingsModel).first()
    if not s:
        s = SettingsModel(scan_interval_minutes=5, is_active=False)
        db.add(s)
        db.commit()
        db.refresh(s)
    return s


@router.get("", response_model=SettingsResponse)
def get_settings(db: Session = Depends(get_db)):
    """Get current app settings."""
    return _get_or_create_settings(db)


@router.put("", response_model=SettingsResponse)
def update_settings(data: SettingsUpdate, db: Session = Depends(get_db)):
    """Update app settings (scan interval, active state)."""
    s = _get_or_create_settings(db)
    if data.scan_interval_minutes is not None:
        s.scan_interval_minutes = data.scan_interval_minutes
    if data.is_active is not None:
        s.is_active = data.is_active
        if data.is_active and s.gmail_token_json:
            start_scheduler(s.scan_interval_minutes)
        elif not data.is_active:
            stop_scheduler()
    db.commit()
    db.refresh(s)
    return s


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(db: Session = Depends(get_db)):
    """Get dashboard overview stats."""
    s = db.query(SettingsModel).first()
    return DashboardStats(
        total_emails=db.query(Email).count(),
        drafts_generated=db.query(Email).filter(Email.draft_generated == True).count(),
        total_documents=db.query(Document).count(),
        active_intents=db.query(Intent).filter(Intent.is_active == True).count(),
        gmail_connected=bool(s and s.gmail_token_json),
        gmail_email=s.gmail_email if s else None,
    )


@router.post("/test-classify", response_model=ClassifyResponse)
def test_classify(data: ClassifyRequest, db: Session = Depends(get_db)):
    """Test intent classification + draft generation without Gmail."""
    intents = db.query(Intent).filter(Intent.is_active == True).all()
    if not intents:
        raise HTTPException(status_code=400, detail="No active intents configured")

    intent_list = [
        {"id": i.id, "name": i.name, "description": i.description or ""}
        for i in intents
    ]

    intent_id, intent_name, confidence = classify_email(
        data.subject or "", data.email_body, data.sender or "", intent_list
    )

    if not intent_id:
        raise HTTPException(status_code=400, detail="Classification failed")

    intent_obj = db.query(Intent).filter(Intent.id == intent_id).first()

    # RAG retrieval
    query_text = f"{data.subject or ''}\n{data.email_body[:1000]}"
    similar_docs = search_similar(db, query_text, top_k=3)
    rag_context = [doc.content[:2000] for doc in similar_docs]

    draft = generate_draft(
        subject=data.subject or "(No Subject)",
        body=data.email_body,
        sender=data.sender or "test@example.com",
        sender_name=data.sender or "Test User",
        intent_name=intent_name or "General",
        response_template=intent_obj.response_template if intent_obj else None,
        rag_context=rag_context,
    )

    return ClassifyResponse(
        intent_name=intent_name or "Unknown",
        intent_id=intent_id,
        confidence=confidence,
        generated_draft=draft,
    )
