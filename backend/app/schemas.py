from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


# --- Intent Schemas ---
class IntentBase(BaseModel):
    name: str
    description: Optional[str] = None
    response_template: Optional[str] = None
    is_active: bool = True


class IntentCreate(IntentBase):
    pass


class IntentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    response_template: Optional[str] = None
    is_active: Optional[bool] = None


class IntentResponse(IntentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Document Schemas ---
class DocumentBase(BaseModel):
    title: str
    content: str
    file_name: Optional[str] = None
    file_type: Optional[str] = None


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    title: str
    content: str
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Email Schemas ---
class EmailResponse(BaseModel):
    id: int
    gmail_message_id: str
    subject: Optional[str] = None
    sender: Optional[str] = None
    sender_name: Optional[str] = None
    body_text: Optional[str] = None
    received_at: Optional[datetime] = None
    classified_intent_id: Optional[int] = None
    intent_name: Optional[str] = None
    confidence_score: Optional[float] = None
    draft_generated: bool = False
    draft_id: Optional[str] = None
    draft_body: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# --- Settings Schemas ---
class SettingsResponse(BaseModel):
    id: int
    gmail_email: Optional[str] = None
    scan_interval_minutes: int = 5
    is_active: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SettingsUpdate(BaseModel):
    scan_interval_minutes: Optional[int] = None
    is_active: Optional[bool] = None


# --- Gmail Auth Schemas ---
class GmailAuthInitResponse(BaseModel):
    auth_url: str


class GmailAuthCallbackRequest(BaseModel):
    code: str


class GmailStatusResponse(BaseModel):
    connected: bool
    email: Optional[str] = None


# --- Test / Classify Schemas ---
class ClassifyRequest(BaseModel):
    email_body: str
    subject: Optional[str] = None
    sender: Optional[str] = None


class ClassifyResponse(BaseModel):
    intent_name: str
    intent_id: int
    confidence: float
    generated_draft: str


# --- Dashboard Schemas ---
class DashboardStats(BaseModel):
    total_emails: int
    drafts_generated: int
    total_documents: int
    active_intents: int
    gmail_connected: bool
    gmail_email: Optional[str] = None
