"""Draft generator — creates context-aware email replies using Gemini + RAG."""

import json
from typing import Optional, List

from google import genai

from app.config import settings

client = genai.Client(api_key=settings.google_api_key)
MODEL = "gemini-2.0-flash"


def generate_draft(
    subject: str,
    body: str,
    sender: str,
    sender_name: str,
    intent_name: str,
    response_template: Optional[str],
    rag_context: List[str],
) -> str:
    """
    Generate a professional draft reply using the LLM.

    Args:
        subject: Original email subject.
        body: Original email body.
        sender: Sender email/name.
        sender_name: Extracted sender display name.
        intent_name: Classified intent name.
        response_template: Optional template with placeholders.
        rag_context: List of relevant document excerpts from RAG.

    Returns:
        Generated draft reply text.
    """
    context_section = ""
    if rag_context:
        docs_text = "\n---\n".join(rag_context[:3])
        context_section = f"""
RELEVANT CONTEXT FROM MY DOCUMENTS:
{docs_text}
"""

    template_section = ""
    if response_template:
        template_section = f"""
RESPONSE TEMPLATE/GUIDELINES:
{response_template}
"""

    prompt = f"""You are a professional email assistant. Generate a polished draft reply to the following email.

ORIGINAL EMAIL:
From: {sender}
Subject: {subject}
Body:
{body[:3000]}

CLASSIFIED INTENT: {intent_name}
{template_section}
{context_section}

INSTRUCTIONS:
1. Write a professional, friendly reply that directly addresses the email content.
2. If the intent is "Job Recruitment", express interest and reference relevant skills/experience from the context documents.
3. If the intent is "Document Request", acknowledge receipt with a thank you.
4. If the intent is "Meeting Request", confirm availability and express willingness to meet.
5. Use information from the context documents to personalize the response where relevant.
6. Address the sender by name ({sender_name}).
7. Keep the tone professional yet warm.
8. Do NOT include subject line or headers — only the email body text.
9. Include an appropriate sign-off.

Generate ONLY the email body text, nothing else."""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        print(f"Draft generation error: {e}")
        return f"[Auto-draft generation failed: {e}]"
