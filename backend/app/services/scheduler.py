"""Background scheduler for periodic inbox scanning and draft generation."""

import json
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Settings as SettingsModel, Email, Intent
from app.services.gmail_service import GmailService
from app.services.classifier import classify_email
from app.services.rag_service import search_similar
from app.services.draft_generator import generate_draft
from app.utils.helpers import extract_sender_name, extract_email_address

scheduler = BackgroundScheduler()


def process_inbox():
    """Main pipeline: fetch emails → classify → RAG → generate draft → save."""
    db: Session = SessionLocal()
    try:
        # Load settings
        app_settings = db.query(SettingsModel).first()
        if not app_settings or not app_settings.is_active:
            return
        if not app_settings.gmail_token_json:
            return

        # Authenticate Gmail
        gmail = GmailService()
        if not gmail.authenticate_from_token(
            app_settings.gmail_token_json,
            app_settings.gmail_credentials_json,
        ):
            return

        # Update token if refreshed
        refreshed_token = gmail.get_refreshed_token_json()
        if refreshed_token and refreshed_token != app_settings.gmail_token_json:
            app_settings.gmail_token_json = refreshed_token
            db.commit()

        # Fetch emails
        raw_emails = gmail.get_inbox_emails(max_results=10)

        # Get active intents
        intents = db.query(Intent).filter(Intent.is_active == True).all()
        if not intents:
            return
        intent_list = [
            {"id": i.id, "name": i.name, "description": i.description or ""}
            for i in intents
        ]

        for email_data in raw_emails:
            # Skip already processed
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
            intent_id, intent_name, confidence = classify_email(
                subject, body, sender, intent_list
            )

            # Get intent details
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

            # Save to DB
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

        print(f"Inbox scan complete. Processed {len(raw_emails)} emails.")
    except Exception as e:
        print(f"Scheduler error: {e}")
        db.rollback()
    finally:
        db.close()


def start_scheduler(interval_minutes: int = 5):
    """Start the background scheduler with the given interval."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
    scheduler.add_job(
        process_inbox,
        "interval",
        minutes=interval_minutes,
        id="inbox_scanner",
        replace_existing=True,
    )
    scheduler.start()
    print(f"Scheduler started: scanning every {interval_minutes} minutes.")


def stop_scheduler():
    """Stop the background scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        print("Scheduler stopped.")
