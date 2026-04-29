"""
send.py — Reads output/emails.csv and sends emails via Gmail
in daily batches with delays to avoid spam detection.

Run ONLY after reviewing output/emails.csv carefully!
Run: python send.py
"""

import csv
import smtplib
import ssl
import time
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import GMAIL_ADDRESS, GMAIL_APP_PASSWORD, EMAILS_PER_DAY, DELAY_BETWEEN_SENDS

INPUT_FILE  = os.path.join("output", "emails.csv")
SENT_LOG    = os.path.join("output", "sent_log.csv")


def clean_body(email_text: str) -> str:
    """Remove the Subject: line from the body before sending."""
    lines = email_text.splitlines()
    body_lines = [l for l in lines if not l.lower().startswith("subject:")]
    return "\n".join(body_lines).strip()


def send_email(smtp: smtplib.SMTP_SSL, to_addr: str, subject: str, body: str) -> bool:
    try:
        msg = MIMEMultipart("alternative")
        msg["From"]    = GMAIL_ADDRESS
        msg["To"]      = to_addr
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))
        smtp.sendmail(GMAIL_ADDRESS, to_addr, msg.as_string())
        return True
    except Exception as e:
        print(f"    ✗ Send failed: {e}")
        return False


def load_already_sent() -> set:
    sent = set()
    if os.path.exists(SENT_LOG):
        with open(SENT_LOG, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                sent.add(row["contact_email"])
    return sent


def append_log(row: dict):
    file_exists = os.path.exists(SENT_LOG)
    with open(SENT_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["company_name", "contact_email", "subject", "sent_at"])
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def main():
    if not os.path.exists(INPUT_FILE):
        print("❌ output/emails.csv not found. Run generate.py first.")
        return

    with open(INPUT_FILE, newline="", encoding="utf-8") as f:
        all_rows = [r for r in csv.DictReader(f) if r["status"] == "generated"]

    already_sent = load_already_sent()
    pending = [r for r in all_rows if r["contact_email"] not in already_sent]

    if not pending:
        print("✅ No pending emails. Everyone has been contacted already.")
        return

    # Limit to today's batch
    batch = pending[:EMAILS_PER_DAY]
    print(f"📬 Ready to send {len(batch)} emails today (limit: {EMAILS_PER_DAY}/day)")
    print(f"    {len(pending) - len(batch)} remaining for future days\n")

    # Final confirmation
    print("Companies in today's batch:")
    for r in batch:
        print(f"  → {r['company_name']} <{r['contact_email']}>")

    confirm = input(f"\nType YES to send {len(batch)} emails: ").strip()
    if confirm.upper() != "YES":
        print("Aborted. No emails sent.")
        return

    context = ssl.create_default_context()
    sent_count = 0

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
        smtp.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        print()

        for i, row in enumerate(batch, 1):
            subject = row["subject"] or "Internship Application — Tejasveer Singh"
            body    = clean_body(row["email_body"])

            print(f"[{i}/{len(batch)}] Sending to {row['company_name']} ({row['contact_email']})...", end=" ")
            success = send_email(smtp, row["contact_email"], subject, body)

            if success:
                print("✓ Sent")
                append_log({
                    "company_name":  row["company_name"],
                    "contact_email": row["contact_email"],
                    "subject":       subject,
                    "sent_at":       datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
                sent_count += 1

            # Delay between sends (skip after last email)
            if i < len(batch):
                print(f"    ⏳ Waiting {DELAY_BETWEEN_SENDS}s before next send...")
                time.sleep(DELAY_BETWEEN_SENDS)

    print(f"\n✅ Done! {sent_count}/{len(batch)} emails sent successfully.")
    print(f"📋 Log saved to: {SENT_LOG}")

    remaining = len(pending) - sent_count
    if remaining > 0:
        print(f"📅 Run again tomorrow to send the next batch ({remaining} remaining).")


if __name__ == "__main__":
    main()
