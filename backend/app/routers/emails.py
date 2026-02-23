"""Email endpoints — list processed emails, trigger scan."""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Email, Intent, Settings as SettingsModel
from app.schemas import EmailResponse
from app.services.gmail_service import GmailService
from app.services.classifier import classify_email
from app.services.rag_service import search_similar
from app.services.draft_generator import generate_draft
from app.utils.helpers import extract_sender_name, extract_email_address

router = APIRouter(prefix="/api/emails", tags=["Emails"])


@router.get("", response_model=List[EmailResponse])
def list_emails(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """List all processed emails, newest first."""
    emails = (
        db.query(Email)
        .order_by(Email.received_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    result = []
    for e in emails:
        data = EmailResponse.model_validate(e)
        if e.intent:
            data.intent_name = e.intent.name
        result.append(data)
    return result


@router.get("/{email_id}", response_model=EmailResponse)
def get_email(email_id: int, db: Session = Depends(get_db)):
    """Get a single processed email by ID."""
    e = db.query(Email).filter(Email.id == email_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Email not found")
    data = EmailResponse.model_validate(e)
    if e.intent:
        data.intent_name = e.intent.name
    return data


@router.post("/scan")
def scan_inbox(db: Session = Depends(get_db)):
    """Manually trigger an inbox scan + classification + draft generation."""
    s = db.query(SettingsModel).first()
    if not s or not s.gmail_token_json:
        raise HTTPException(status_code=400, detail="Gmail not connected")

    gmail = GmailService()
    if not gmail.authenticate_from_token(s.gmail_token_json, s.gmail_credentials_json):
        raise HTTPException(status_code=400, detail="Gmail auth failed")

    # Update token if refreshed
    refreshed_token = gmail.get_refreshed_token_json()
    if refreshed_token and refreshed_token != s.gmail_token_json:
        s.gmail_token_json = refreshed_token
        db.commit()

    # Fetch emails
    raw_emails = gmail.get_inbox_emails(max_results=10)

    # Get active intents
    intents = db.query(Intent).filter(Intent.is_active == True).all()
    intent_list = [
        {"id": i.id, "name": i.name, "description": i.description or ""}
        for i in intents
    ]

    processed = 0
    for email_data in raw_emails:
        existing = (
            db.query(Email)
            .filter(Email.gmail_message_id == email_data["gmail_message_id"])
            .first()
        )
        if existing:
            continue

        sender = email_data.get("sender", "")
        sender_name = extract_sender_name(sender)
        sender_email = extract_email_address(sender)
        subject = email_data.get("subject", "")
        body = email_data.get("body_text", "")

        # Classify
        intent_id, intent_name, confidence = None, None, 0.0
        if intent_list:
            intent_id, intent_name, confidence = classify_email(
                subject, body, sender, intent_list
            )

        intent_obj = None
        if intent_id:
            intent_obj = db.query(Intent).filter(Intent.id == intent_id).first()

        # RAG retrieval
        query_text = f"{subject}\n{body[:1000]}"
        similar_docs = search_similar(db, query_text, top_k=3)
        rag_context = [doc.content[:2000] for doc in similar_docs]

        # Generate draft
        draft_body = generate_draft(
            subject=subject,
            body=body,
            sender=sender,
            sender_name=sender_name,
            intent_name=intent_name or "General",
            response_template=intent_obj.response_template if intent_obj else None,
            rag_context=rag_context,
        )

        # Create Gmail draft
        draft_id = gmail.create_draft(
            to=sender_email,
            subject=subject,
            body=draft_body,
            thread_id=email_data.get("thread_id"),
            in_reply_to=email_data.get("message_id_header"),
        )

        email_record = Email(
            gmail_message_id=email_data["gmail_message_id"],
            subject=subject,
            sender=sender,
            sender_name=sender_name,
            body_text=body,
            received_at=email_data.get("received_at"),
            classified_intent_id=intent_id,
            confidence_score=confidence,
            draft_generated=draft_id is not None,
            draft_id=draft_id,
            draft_body=draft_body,
        )
        db.add(email_record)
        db.commit()
        processed += 1

    return {"message": f"Scan complete. Processed {processed} new emails."}
