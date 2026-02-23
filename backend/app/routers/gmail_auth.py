"""Gmail OAuth2 authentication endpoints."""

import json
import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Settings as SettingsModel
from app.schemas import GmailAuthInitResponse, GmailStatusResponse
from app.services.gmail_service import GmailService
from app.config import settings as app_config

router = APIRouter(prefix="/api/gmail/auth", tags=["Gmail Auth"])


def _get_or_create_settings(db: Session) -> SettingsModel:
    """Get or create the singleton settings row."""
    s = db.query(SettingsModel).first()
    if not s:
        s = SettingsModel(scan_interval_minutes=5, is_active=False)
        db.add(s)
        db.commit()
        db.refresh(s)
    return s


@router.post("/upload-credentials")
async def upload_credentials(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload Google OAuth credentials.json file."""
    content = await file.read()
    creds_json = content.decode("utf-8")
    # Validate JSON
    try:
        json.loads(creds_json)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON file")

    # Save to DB settings
    s = _get_or_create_settings(db)
    s.gmail_credentials_json = creds_json
    db.commit()

    # Also save to filesystem for the OAuth flow
    os.makedirs(os.path.dirname(app_config.credentials_path), exist_ok=True)
    with open(app_config.credentials_path, "w") as f:
        f.write(creds_json)

    return {"message": "Credentials uploaded successfully"}


@router.get("/init", response_model=GmailAuthInitResponse)
def init_auth(db: Session = Depends(get_db)):
    """Start the Gmail OAuth2 flow — returns the authorization URL."""
    s = _get_or_create_settings(db)
    gmail = GmailService()
    try:
        auth_url = gmail.get_auth_url(s.gmail_credentials_json)
        return GmailAuthInitResponse(auth_url=auth_url)
    except FileNotFoundError:
        raise HTTPException(
            status_code=400,
            detail="Gmail credentials not found. Upload credentials.json first.",
        )


@router.get("/callback")
def auth_callback(code: str, db: Session = Depends(get_db)):
    """Handle the OAuth2 callback — exchange code for tokens."""
    s = _get_or_create_settings(db)
    gmail = GmailService()
    try:
        token_data = gmail.exchange_code(code, s.gmail_credentials_json)
        s.gmail_token_json = json.dumps(token_data)

        # Get user email
        gmail.authenticate_from_token(s.gmail_token_json, s.gmail_credentials_json)
        email = gmail.get_user_email()
        if email:
            s.gmail_email = email
        s.is_active = True
        db.commit()

        # Return a nice HTML page that closes itself
        return {
            "message": "Gmail connected successfully",
            "email": email,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth error: {str(e)}")


@router.get("/status", response_model=GmailStatusResponse)
def auth_status(db: Session = Depends(get_db)):
    """Check if Gmail is connected."""
    s = db.query(SettingsModel).first()
    if not s or not s.gmail_token_json:
        return GmailStatusResponse(connected=False)

    gmail = GmailService()
    connected = gmail.authenticate_from_token(
        s.gmail_token_json, s.gmail_credentials_json
    )
    return GmailStatusResponse(
        connected=connected,
        email=s.gmail_email if connected else None,
    )


@router.post("/disconnect")
def disconnect_gmail(db: Session = Depends(get_db)):
    """Disconnect Gmail account."""
    s = db.query(SettingsModel).first()
    if s:
        s.gmail_token_json = None
        s.gmail_email = None
        s.is_active = False
        db.commit()
    return {"message": "Gmail disconnected"}
