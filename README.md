# 📬 Cold Email Bot

> AI-powered cold email automation for internship and job outreach — fully free, runs from your terminal.

---

## What it does

Reads a list of target companies, generates a **personalized cold email for each one** using your resume and projects as context, sends them via your Gmail in daily batches, tracks replies and bounces, and automatically follows up on no-replies after 7 days.

Built for students and job seekers who want to reach out to 50+ companies without writing 50 different emails manually.

---

## Features

- 🤖 **AI-generated emails** — personalized per company using Llama 3.3 70B (via Groq, free)
- 📤 **Automated sending** — batches of 20/day via Gmail to stay under spam thresholds
- 📊 **Reply tracking** — scans your inbox and categorizes every response (positive, bounced, portal redirect, referral only, auto-reply, no reply)
- 🔁 **Follow-up automation** — sends a short follow-up to no-replies after 7 days
- 🔒 **Secret-safe** — credentials stored in `.env`, never hardcoded

---

## Project Structure

```
cold-email-bot/
├── config.py            ← your profile + settings (reads from .env)
├── companies.csv        ← your target company list
├── generate.py          ← generates emails using Groq API
├── send.py              ← sends emails via Gmail SMTP
├── daily_summary.py     ← scans inbox for replies + bounces
├── follow_up.py         ← sends follow-ups to no-replies
├── .env.example         ← template for your secrets
└── output/
    ├── emails.csv       ← generated emails (review before sending)
    ├── sent_log.csv     ← log of every sent email
    ├── followup_log.csv ← log of every follow-up sent
    └── daily_summary.csv← reply status for every company
```

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/TejasveerSingh3010/cold-email-bot.git
cd cold-email-bot
```

### 2. Install dependencies
```bash
pip install groq python-dotenv
```

### 3. Get a free Groq API key
- Go to [console.groq.com](https://console.groq.com)
- Sign up → API Keys → Create API key (no credit card needed)

### 4. Set up Gmail App Password
- Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
- 2-Step Verification must be ON
- Create an App Password → copy the 16-character code

### 5. Create your `.env` file
```bash
cp .env.example .env
```
Fill in your values:
```
GROQ_API_KEY=your_groq_key_here
GMAIL_ADDRESS=your_gmail@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
```

### 6. Update your profile
Open `config.py` and edit the `PROFILE` block with your own details — name, education, projects, skills.

### 7. Add your target companies
Edit `companies.csv`. Each row needs:

| Column | Description |
|---|---|
| `company_name` | Company name |
| `domain` | What they work on |
| `role_type` | `ml_ai`, `swe`, or `data` |
| `contact_email` | HR/tech team email |
| `notes` | Specific detail about the company |

---

## Usage

### Generate emails
```bash
python generate.py
```
Writes personalized emails for every company in `companies.csv` → saved to `output/emails.csv`.
**Always review this file before sending.**

### Send emails
```bash
python send.py
```
Sends 20 emails per day with 45s gaps between sends. Tracks everything in `output/sent_log.csv`. Safe to re-run — never double-sends.

### Check replies and bounces
```bash
python daily_summary.py
```
Scans your Gmail inbox and categorizes every response:

| Status | Meaning |
|---|---|
| 🟢 POSITIVE | They're interested — reply ASAP |
| 🔴 BOUNCED | Invalid email — fix in companies.csv |
| 🔵 PORTAL_REDIRECT | "Apply on our portal" |
| 🟡 REFERRAL_ONLY | "Only via referral" |
| ⚪ AUTO_REPLY | Out of office |
| ⬛ NO_REPLY | Nothing back yet |

Saves full report to `output/daily_summary.csv`.

### Send follow-ups
```bash
python follow_up.py
```
Finds all NO_REPLY emails older than 7 days and sends a short 3-line follow-up. Skips bounced, positive, and portal-redirect companies automatically.

---

## Weekly Workflow

```
Day 0    →  python generate.py
Day 0    →  python send.py         (batch 1: companies 1-20)
Day 1    →  python send.py         (batch 2: companies 21-40)
Day 2    →  python send.py         (batch 3: companies 41-49)

Anytime  →  python daily_summary.py

Day 7+   →  python follow_up.py
```

---

## Cost

**$0.** Groq's free tier gives 14,400 requests/day — more than enough for hundreds of emails. Gmail sending is free. No credit card required anywhere.

---

## Notes

- Keep `EMAILS_PER_DAY` at 20 or below to avoid Gmail spam flags
- Enable IMAP in Gmail settings for `daily_summary.py` to work (Settings → See all settings → Forwarding and POP/IMAP → Enable IMAP)
- The `output/` folder is gitignored — your generated emails and sent logs stay local
- Never commit your `.env` file

---

## Tech Stack

Python · Groq API (Llama 3.3 70B) · Gmail SMTP + IMAP · CSV

