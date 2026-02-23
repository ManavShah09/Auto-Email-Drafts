"""Gmail API service — OAuth2 auth, read inbox, create drafts."""

import os
import json
import base64
from typing import Optional, List, Dict, Any
from datetime import datetime
from email.mime.text import MIMEText

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from app.config import settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.modify",
]

REDIRECT_URI = "http://localhost:8000/api/gmail/auth/callback"


class GmailService:
    """Wraps Gmail API operations."""

    def __init__(self):
        self.service = None
        self.credentials: Optional[Credentials] = None

    def get_auth_url(self, credentials_json: Optional[str] = None) -> str:
        """Generate the Google OAuth2 authorization URL."""
        creds_data = self._get_credentials_data(credentials_json)
        flow = Flow.from_client_config(
            creds_data,
            scopes=SCOPES,
            redirect_uri=REDIRECT_URI,
        )
        auth_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
        )
        return auth_url

    def exchange_code(self, code: str, credentials_json: Optional[str] = None) -> dict:
        """Exchange the authorization code for tokens."""
        creds_data = self._get_credentials_data(credentials_json)
        flow = Flow.from_client_config(
            creds_data,
            scopes=SCOPES,
            redirect_uri=REDIRECT_URI,
        )
        flow.fetch_token(code=code)
        creds = flow.credentials
        token_data = {
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "scopes": list(creds.scopes) if creds.scopes else SCOPES,
        }
        return token_data

    def authenticate_from_token(
        self, token_json: str, credentials_json: Optional[str] = None
    ) -> bool:
        """Authenticate using stored token JSON."""
        try:
            token_data = json.loads(token_json)
            self.credentials = Credentials(
                token=token_data.get("token"),
                refresh_token=token_data.get("refresh_token"),
                token_uri=token_data.get("token_uri"),
                client_id=token_data.get("client_id"),
                client_secret=token_data.get("client_secret"),
                scopes=token_data.get("scopes", SCOPES),
            )
            if self.credentials.expired and self.credentials.refresh_token:
                self.credentials.refresh(Request())
            self.service = build("gmail", "v1", credentials=self.credentials)
            return True
        except Exception as e:
            print(f"Gmail auth error: {e}")
            return False

    def get_user_email(self) -> Optional[str]:
        """Get the authenticated user's email address."""
        if not self.service:
            return None
        try:
            profile = self.service.users().getProfile(userId="me").execute()
            return profile.get("emailAddress")
        except Exception:
            return None

    def get_refreshed_token_json(self) -> Optional[str]:
        """Return the current credentials as JSON (with refreshed token)."""
        if not self.credentials:
            return None
        return json.dumps(
            {
                "token": self.credentials.token,
                "refresh_token": self.credentials.refresh_token,
                "token_uri": self.credentials.token_uri,
                "client_id": self.credentials.client_id,
                "client_secret": self.credentials.client_secret,
                "scopes": list(self.credentials.scopes)
                if self.credentials.scopes
                else SCOPES,
            }
        )

    def get_inbox_emails(self, max_results: int = 20) -> List[Dict[str, Any]]:
        """Fetch primary inbox emails (not spam, not promotions)."""
        if not self.service:
            return []
        try:
            results = (
                self.service.users()
                .messages()
                .list(
                    userId="me",
                    labelIds=["INBOX", "CATEGORY_PRIMARY"],
                    maxResults=max_results,
                )
                .execute()
            )
            messages = results.get("messages", [])
            emails = []
            for msg_info in messages:
                msg = (
                    self.service.users()
                    .messages()
                    .get(userId="me", id=msg_info["id"], format="full")
                    .execute()
                )
                email_data = self._parse_message(msg)
                if email_data:
                    emails.append(email_data)
            return emails
        except Exception as e:
            print(f"Error fetching emails: {e}")
            return []

    def create_draft(
        self, to: str, subject: str, body: str, thread_id: Optional[str] = None,
        in_reply_to: Optional[str] = None
    ) -> Optional[str]:
        """Create a draft reply in Gmail."""
        if not self.service:
            return None
        try:
            message = MIMEText(body)
            message["to"] = to
            message["subject"] = f"Re: {subject}" if not subject.startswith("Re:") else subject
            if in_reply_to:
                message["In-Reply-To"] = in_reply_to
                message["References"] = in_reply_to
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            draft_body: Dict[str, Any] = {"message": {"raw": raw}}
            if thread_id:
                draft_body["message"]["threadId"] = thread_id
            draft = (
                self.service.users()
                .drafts()
                .create(userId="me", body=draft_body)
                .execute()
            )
            return draft.get("id")
        except Exception as e:
            print(f"Error creating draft: {e}")
            return None

    def _parse_message(self, msg: dict) -> Optional[Dict[str, Any]]:
        """Parse a Gmail API message into a clean dict."""
        try:
            headers = {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}
            body = self._get_body(msg["payload"])
            internal_date = msg.get("internalDate")
            received_at = None
            if internal_date:
                received_at = datetime.fromtimestamp(int(internal_date) / 1000)
            return {
                "gmail_message_id": msg["id"],
                "thread_id": msg.get("threadId"),
                "subject": headers.get("subject", "(No Subject)"),
                "sender": headers.get("from", ""),
                "body_text": body,
                "received_at": received_at,
                "message_id_header": headers.get("message-id", ""),
            }
        except Exception:
            return None

    def _get_body(self, payload: dict) -> str:
        """Recursively extract the text body from a message payload."""
        if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
        parts = payload.get("parts", [])
        for part in parts:
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
        for part in parts:
            result = self._get_body(part)
            if result:
                return result
        return ""

    def _get_credentials_data(self, credentials_json: Optional[str] = None) -> dict:
        """Load credentials from JSON string or file."""
        if credentials_json:
            return json.loads(credentials_json)
        creds_path = settings.credentials_path
        if os.path.exists(creds_path):
            with open(creds_path, "r") as f:
                return json.load(f)
        raise FileNotFoundError(
            "No Gmail credentials found. Upload credentials.json via the admin UI."
        )


gmail_service = GmailService()
