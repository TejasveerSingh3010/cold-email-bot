"""
check_bounces.py — Checks your Gmail inbox for bounce-back emails
and flags them in output/bounces.csv so you know which addresses failed.

Run any time after sending:  python check_bounces.py
"""

import imaplib
import email
import csv
import os
from email.header import decode_header
from config import GMAIL_ADDRESS, GMAIL_APP_PASSWORD

SENT_LOG    = os.path.join("output", "sent_log.csv")
BOUNCES_FILE = os.path.join("output", "bounces.csv")

# Keywords that appear in bounce/delivery-failure emails
BOUNCE_KEYWORDS = [
    "delivery status notification",
    "mail delivery failed",
    "delivery failure",
    "undeliverable",
    "returned mail",
    "mailer-daemon",
    "postmaster",
    "delivery has failed",
    "message not delivered",
    "address not found",
    "user unknown",
    "no such user",
    "invalid address",
]


def decode_str(s):
    if s is None:
        return ""
    parts = decode_header(s)
    result = []
    for part, enc in parts:
        if isinstance(part, bytes):
            result.append(part.decode(enc or "utf-8", errors="replace"))
        else:
            result.append(part)
    return " ".join(result)


def load_sent_emails() -> dict:
    """Returns {contact_email: company_name} from sent_log."""
    sent = {}
    if not os.path.exists(SENT_LOG):
        return sent
    with open(SENT_LOG, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sent[row["contact_email"].lower()] = row["company_name"]
    return sent


def extract_bounced_address(body: str) -> str:
    """Try to pull the failed email address out of the bounce body."""
    import re
    # Common patterns in bounce emails
    patterns = [
        r"(?:to|for|address|recipient)[:\s]+([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})",
        r"<([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})>",
        r"([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})",
    ]
    for pattern in patterns:
        match = re.search(pattern, body, re.IGNORECASE)
        if match:
            addr = match.group(1).lower()
            # Skip our own address
            if addr != GMAIL_ADDRESS.lower():
                return addr
    return ""


def check_bounces():
    os.makedirs("output", exist_ok=True)
    sent_emails = load_sent_emails()

    if not sent_emails:
        print("No sent emails found in sent_log.csv yet.")
        return

    print(f"Connecting to Gmail...")
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
    mail.select("inbox")

    print(f"Scanning inbox for bounce emails...")

    # Search for emails from mailer-daemon or postmaster
    bounces_found = []

    for search_term in ["MAILER-DAEMON", "postmaster"]:
        _, data = mail.search(None, f'FROM "{search_term}"')
        ids = data[0].split()

        for msg_id in ids:
            _, msg_data = mail.fetch(msg_id, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])

            subject = decode_str(msg.get("Subject", "")).lower()
            from_addr = decode_str(msg.get("From", "")).lower()

            # Check if it looks like a bounce
            is_bounce = any(kw in subject or kw in from_addr for kw in BOUNCE_KEYWORDS)
            if not is_bounce:
                continue

            # Extract body text
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body += part.get_payload(decode=True).decode("utf-8", errors="replace")
            else:
                body = msg.get_payload(decode=True).decode("utf-8", errors="replace")

            # Try to find which email address bounced
            bounced_addr = extract_bounced_address(body)

            # Match against our sent list
            company = sent_emails.get(bounced_addr, "Unknown")

            bounces_found.append({
                "bounced_email": bounced_addr or "could not extract",
                "company_name":  company,
                "bounce_subject": decode_str(msg.get("Subject", "")),
                "from":          decode_str(msg.get("From", "")),
            })

    mail.logout()

    if not bounces_found:
        print("\nNo bounces detected! All emails appear to have been delivered.")
        return

    # Deduplicate by bounced_email
    seen = set()
    unique_bounces = []
    for b in bounces_found:
        if b["bounced_email"] not in seen:
            seen.add(b["bounced_email"])
            unique_bounces.append(b)

    # Write bounces CSV
    with open(BOUNCES_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["bounced_email", "company_name", "bounce_subject", "from"])
        writer.writeheader()
        writer.writerows(unique_bounces)

    print(f"\n⚠️  {len(unique_bounces)} bounce(s) detected:\n")
    for b in unique_bounces:
        print(f"  ✗ {b['company_name']} — {b['bounced_email']}")

    print(f"\nFull details saved to: {BOUNCES_FILE}")
    print(f"\nNext steps for bounced companies:")
    print(f"  1. Open companies.csv")
    print(f"  2. Find the bounced company and update the contact_email")
    print(f"  3. Run generate.py → send.py again (already-sent ones are skipped)")


if __name__ == "__main__":
    check_bounces()
