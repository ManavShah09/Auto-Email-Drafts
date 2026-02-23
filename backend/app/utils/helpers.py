"""Utility helpers for parsing email content and documents."""

import re
import io
from typing import Optional


def extract_sender_name(sender: str) -> str:
    """Extract the display name from a sender string like 'John Doe <john@example.com>'."""
    if not sender:
        return "Unknown"
    match = re.match(r'^"?([^"<]+)"?\s*<', sender)
    if match:
        return match.group(1).strip()
    return sender.split("@")[0] if "@" in sender else sender


def extract_email_address(sender: str) -> str:
    """Extract just the email address from a sender string."""
    if not sender:
        return ""
    match = re.search(r'<([^>]+)>', sender)
    if match:
        return match.group(1)
    return sender.strip()


def truncate_text(text: str, max_length: int = 4000) -> str:
    """Truncate text to max_length while preserving word boundaries."""
    if len(text) <= max_length:
        return text
    truncated = text[:max_length]
    last_space = truncated.rfind(" ")
    if last_space > max_length * 0.8:
        return truncated[:last_space] + "..."
    return truncated + "..."


def parse_pdf(file_bytes: bytes) -> str:
    """Extract text content from a PDF file."""
    from PyPDF2 import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return "\n\n".join(text_parts)


def parse_docx(file_bytes: bytes) -> str:
    """Extract text content from a DOCX file."""
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    text_parts = []
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text)
    return "\n\n".join(text_parts)


def parse_document(file_bytes: bytes, file_name: str) -> str:
    """Parse a document file based on its extension."""
    ext = file_name.lower().rsplit(".", 1)[-1] if "." in file_name else ""
    if ext == "pdf":
        return parse_pdf(file_bytes)
    elif ext in ("docx", "doc"):
        return parse_docx(file_bytes)
    elif ext in ("txt", "md", "csv", "json"):
        return file_bytes.decode("utf-8", errors="replace")
    else:
        return file_bytes.decode("utf-8", errors="replace")
