from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    Float,
)
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from app.database import Base


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    gmail_email = Column(String(255), nullable=True)
    gmail_token_json = Column(Text, nullable=True)
    gmail_credentials_json = Column(Text, nullable=True)
    scan_interval_minutes = Column(Integer, default=5)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Intent(Base):
    __tablename__ = "intents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    response_template = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    emails = relationship("Email", back_populates="intent")


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, autoincrement=True)
    gmail_message_id = Column(String(255), unique=True, nullable=False)
    subject = Column(String(500), nullable=True)
    sender = Column(String(255), nullable=True)
    sender_name = Column(String(255), nullable=True)
    body_text = Column(Text, nullable=True)
    received_at = Column(DateTime, nullable=True)
    classified_intent_id = Column(Integer, ForeignKey("intents.id"), nullable=True)
    confidence_score = Column(Float, nullable=True)
    draft_generated = Column(Boolean, default=False)
    draft_id = Column(String(255), nullable=True)
    draft_body = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    intent = relationship("Intent", back_populates="emails")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    file_name = Column(String(255), nullable=True)
    file_type = Column(String(50), nullable=True)
    embedding = Column(Vector(768), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
