#!/usr/bin/env python3
"""
Gmail Daily Digest
------------------
Fetches the last 24 hours of emails and sends a smart, prioritized summary
back to your inbox every morning.

Free stack:
  - Gmail API (free)
  - Groq API with Llama 3.3 70B (free tier — no credit card required)
  - Runs locally via launchd (no servers, no costs)
"""

import os
import base64
import pickle
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from groq import Groq


# ── CONFIG — loaded from .env file ───────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
YOUR_EMAIL   = os.getenv("YOUR_EMAIL")
# ─────────────────────────────────────────────────────────────────────────────

MAX_BODY_CHARS = 300   # truncate long emails — keeps things fast and free

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH  = os.path.join(SCRIPT_DIR, "token.pickle")
CREDS_PATH  = os.path.join(SCRIPT_DIR, "credentials.json")


# ── AUTHENTICATION ────────────────────────────────────────────────────────────

def get_gmail_service():
    """Authenticate with Gmail and return a service object.

    First run: opens a browser window for you to log in.
    After that: uses the saved token silently.
    """
    creds = None

    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "wb") as f:
            pickle.dump(creds, f)

    return build("gmail", "v1", credentials=creds)


# ── EMAIL FETCHING ────────────────────────────────────────────────────────────

def fetch_emails_last_24h(service):
    """Return a list of email dicts from the past 24 hours."""
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    query = f"after:{int(since.timestamp())}"

    results = service.users().messages().list(userId="me", q=query, maxResults=100).execute()
    messages = results.get("messages", [])

    emails = []
    for msg in messages:
        try:
            msg_data = service.users().messages().get(
                userId="me", id=msg["id"], format="full"
            ).execute()

            headers = {h["name"]: h["value"] for h in msg_data["payload"]["headers"]}
            body    = extract_body(msg_data["payload"])

            if len(body) > MAX_BODY_CHARS:
                body = body[:MAX_BODY_CHARS] + "..."

            emails.append({
                "from":    headers.get("From", "Unknown"),
                "subject": headers.get("Subject", "(no subject)"),
                "date":    headers.get("Date", ""),
                "snippet": msg_data.get("snippet", ""),
                "body":    body,
            })
        except Exception as e:
            print(f"  ⚠️  Skipped one email due to error: {e}")

    return emails


def extract_body(payload):
    """Recursively extract plain text from an email payload."""
    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="ignore")

    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/plain":
            data = part.get("body", {}).get("data", "")
            if data:
                return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
        if part.get("parts"):
            result = extract_body(part)
            if result:
                return result

    return ""


# ── AI SUMMARIZATION ──────────────────────────────────────────────────────────

def summarize_with_groq(emails):
    """Send emails to Groq (Llama 3.3 70B) and get a prioritized digest back."""
    client = Groq(api_key=GROQ_API_KEY)

    if not emails:
        return "No emails received in the last 24 hours. Inbox zero! 🎉"

    email_text = ""
    for i, e in enumerate(emails, 1):
        email_text += f"\n--- Email {i} ---\n"
        email_text += f"From: {e['from']}\n"
        email_text += f"Subject: {e['subject']}\n"
        email_text += f"Preview: {e['snippet']}\n"
        if e["body"].strip():
            email_text += f"Body excerpt: {e['body']}\n"

    prompt = f"""You are a smart executive assistant writing a morning email digest.

Review these emails from the past 24 hours and produce a clear, scannable summary.
Structure it in exactly three sections:

🔴 ACTION REQUIRED
Emails that need a reply, a decision, or some action on my part.
For each: bold the sender name, the subject, and write one sentence on what's needed.
If there are none, say "Nothing urgent."

📬 GOOD TO KNOW
Informational emails worth being aware of — updates, confirmations, news that affects me.
Keep each to one line: sender + subject + one-sentence takeaway.
If there are none, skip this section.

📋 LOW PRIORITY
Newsletters, automated notifications, receipts, marketing, or anything I can safely ignore.
Just list: Sender — Subject. No descriptions needed.
If there are none, skip this section.

Rules:
- Be concise. The whole digest should be readable in under 2 minutes.
- Don't over-explain. Trust that I can read the email myself if I need more detail.
- Prioritize ruthlessly. Most emails are low priority — don't inflate the action required section.
- Write in second person ("You have a meeting..." not "The user has a meeting...")

EMAILS FROM THE PAST 24 HOURS:
{email_text}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,   # lower = more consistent, focused output
    )
    return response.choices[0].message.content


# ── EMAIL SENDING ─────────────────────────────────────────────────────────────

def send_digest_email(service, summary):
    """Format the summary as a clean HTML email and send it."""
    today = datetime.now().strftime("%A, %B %-d")

    # Light HTML formatting — convert newlines and preserve emoji sections
    lines = summary.split("\n")
    html_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            html_lines.append("<br>")
        elif line.startswith("🔴") or line.startswith("📬") or line.startswith("📋"):
            html_lines.append(f'<h3 style="color:#333; margin-top:24px; margin-bottom:8px;">{line}</h3>')
        elif line.startswith("---") or line.startswith("==="):
            html_lines.append('<hr style="border:none; border-top:1px solid #eee; margin:16px 0;">')
        else:
            html_lines.append(f'<p style="margin:4px 0; line-height:1.6;">{line}</p>')

    html_body = "\n".join(html_lines)

    html = f"""
    <html>
    <body style="font-family: -apple-system, Arial, sans-serif; max-width: 660px;
                 margin: 0 auto; padding: 24px; color: #333; background: #fff;">

        <div style="border-bottom: 3px solid #4285F4; padding-bottom: 12px; margin-bottom: 24px;">
            <h1 style="margin:0; font-size:22px; color:#1a1a1a;">
                📧 Daily Email Digest
            </h1>
            <p style="margin:4px 0 0; color:#777; font-size:14px;">{today}</p>
        </div>

        <div style="font-size: 15px;">
            {html_body}
        </div>

        <div style="margin-top: 40px; padding-top: 16px; border-top: 1px solid #eee;
                    color: #aaa; font-size: 12px;">
            Generated by your Gmail Digest script · {len(lines)} emails processed
        </div>

    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"📧 Email Digest — {today}"
    msg["From"]    = YOUR_EMAIL
    msg["To"]      = YOUR_EMAIL
    msg.attach(MIMEText(html, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
    print(f"✅ Digest sent to {YOUR_EMAIL}")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    print("🔄 Starting Gmail Digest...")

    service = get_gmail_service()
    print("✅ Gmail authenticated")

    print("📥 Fetching emails from the last 24 hours...")
    emails = fetch_emails_last_24h(service)
    print(f"   Found {len(emails)} email(s)")

    print("🤖 Summarizing with Groq (Llama 3.3 70B)...")
    summary = summarize_with_groq(emails)

    print("📤 Sending digest to your inbox...")
    send_digest_email(service, summary)

    print("✅ All done!")


if __name__ == "__main__":
    main()
