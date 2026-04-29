"""
generate.py — Reads companies.csv, calls Groq (FREE) to write
a personalized cold email for each company, saves to output/emails.csv

Run: python generate.py
"""

import csv
import os
import re
import time
from groq import Groq
from config import GROQ_API_KEY, MODEL, PROFILE, ROLE_PROJECTS

OUTPUT_DIR     = "output"
OUTPUT_FILE    = os.path.join(OUTPUT_DIR, "emails.csv")
COMPANIES_FILE = "companies.csv"


def get_relevant_projects(role_type: str) -> str:
    projects = ROLE_PROJECTS.get(role_type, ROLE_PROJECTS["swe"])
    return "\n".join(f"  - {p}" for p in projects)


def build_prompt(company: dict) -> str:
    relevant_projects = get_relevant_projects(company["role_type"])
    notes = company.get("notes", "").strip()
    company_hint = f"\nSpecific context about this company: {notes}" if notes else ""

    return f"""You are helping a student write a concise, professional cold email for an internship application.

STUDENT PROFILE:
{PROFILE}

MOST RELEVANT PROJECTS FOR THIS ROLE:
{relevant_projects}

TARGET:
  Company: {company['company_name']}
  Domain:  {company['domain']}
  Role:    {company['role_type'].replace('_', ' ').title()} Internship{company_hint}

INSTRUCTIONS:
- Write a cold email FROM Tejasveer TO the company's hiring/tech team
- Length: 120-160 words (short emails get read, long ones get deleted)
- Tone: Confident but not arrogant, genuine curiosity about their specific domain
- Structure: Hook -> 2-3 relevant skills/projects -> clear ask -> sign-off
- Do NOT use hollow filler phrases like "I am passionate about", "I am a quick learner", "I would love to"
- DO mention something specific about the company's domain to show you've thought about it
- Include a subject line at the very top as: Subject: <your subject here>
- End with Tejasveer's contact info block

Output ONLY the email text. No commentary, no markdown, no labels other than the Subject line.
"""


def extract_subject(email_text: str) -> str:
    for line in email_text.splitlines():
        if line.lower().startswith("subject:"):
            return line.split(":", 1)[1].strip()
    return "Internship Application - Tejasveer Singh"


def generate_email_with_retry(client, company: dict) -> str:
    prompt = build_prompt(company)
    max_retries = 5

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            err = str(e)
            if "429" in err or "rate_limit" in err.lower():
                wait = 30
                match = re.search(r"try again in ([0-9.]+)s", err)
                if match:
                    wait = int(float(match.group(1))) + 3
                print(f"\n    Waiting {wait}s (rate limit, attempt {attempt+1}/{max_retries})...", end=" ", flush=True)
                time.sleep(wait)
            else:
                raise

    raise Exception("Max retries exceeded.")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    client = Groq(api_key=GROQ_API_KEY)

    with open(COMPANIES_FILE, newline="", encoding="utf-8") as f:
        companies = list(csv.DictReader(f))

    print(f"Found {len(companies)} companies. Generating emails...\n")

    results = []
    for i, company in enumerate(companies, 1):
        print(f"[{i}/{len(companies)}] {company['company_name']}...", end=" ", flush=True)
        try:
            email_text = generate_email_with_retry(client, company)
            results.append({
                "company_name":  company["company_name"],
                "role_type":     company["role_type"],
                "contact_email": company["contact_email"],
                "subject":       extract_subject(email_text),
                "email_body":    email_text,
                "status":        "generated",
            })
            print("done")
        except Exception as e:
            print(f"FAILED: {e}")
            results.append({
                "company_name":  company["company_name"],
                "role_type":     company["role_type"],
                "contact_email": company["contact_email"],
                "subject":       "",
                "email_body":    f"ERROR: {e}",
                "status":        "failed",
            })

        if i < len(companies):
            time.sleep(3)

    fieldnames = ["company_name", "role_type", "contact_email", "subject", "email_body", "status"]
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    success = sum(1 for r in results if r["status"] == "generated")
    print(f"\nDone! {success}/{len(companies)} emails generated.")
    print(f"Review them at: {OUTPUT_FILE}")
    print(f"\nALWAYS review the emails before sending!")


if __name__ == "__main__":
    main()
