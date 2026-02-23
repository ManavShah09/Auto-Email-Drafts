"""LLM-based email intent classifier using Google Gemini."""

import json
from typing import Optional, List, Dict, Tuple

from google import genai

from app.config import settings


client = genai.Client(api_key=settings.google_api_key)
MODEL = "gemini-2.0-flash"


def classify_email(
    subject: str,
    body: str,
    sender: str,
    intents: List[Dict[str, str]],
) -> Tuple[Optional[int], Optional[str], float]:
    """
    Classify an email into one of the configured intents.

    Args:
        subject: Email subject line.
        body: Email body text.
        sender: Sender address/name.
        intents: List of dicts with 'id', 'name', 'description'.

    Returns:
        Tuple of (intent_id, intent_name, confidence_score).
        Returns (None, None, 0.0) if classification fails or no match.
    """
    if not intents:
        return None, None, 0.0

    intents_desc = "\n".join(
        [f"- ID: {i['id']}, Name: \"{i['name']}\", Description: \"{i['description']}\""
         for i in intents]
    )

    prompt = f"""You are an email intent classifier. Analyze the following email and classify it into one of the provided intents.

AVAILABLE INTENTS:
{intents_desc}

EMAIL:
From: {sender}
Subject: {subject}
Body:
{body[:3000]}

INSTRUCTIONS:
1. Analyze the email content carefully.
2. Match it to the most appropriate intent from the list above.
3. If no intent matches well, use the intent that is closest but assign a lower confidence.
4. Respond ONLY with a valid JSON object in this exact format:
{{
    "intent_id": <the matching intent ID as integer>,
    "intent_name": "<the matching intent name>",
    "confidence": <confidence score between 0.0 and 1.0>
}}

Respond with ONLY the JSON, no other text."""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
        )
        result_text = response.text.strip()
        # Clean up markdown code blocks if present
        if result_text.startswith("```"):
            result_text = result_text.split("\n", 1)[1]
            result_text = result_text.rsplit("```", 1)[0].strip()

        result = json.loads(result_text)
        return (
            result.get("intent_id"),
            result.get("intent_name"),
            float(result.get("confidence", 0.0)),
        )
    except Exception as e:
        print(f"Classification error: {e}")
        return None, None, 0.0
