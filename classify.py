from pydantic import BaseModel
import json
import ollama
from typing import Literal
from datetime import date

with open("data/sample_emails.json", "r", encoding="utf-8") as f:
    sample_mails = json.load(f)

class EmailResult(BaseModel):
    summary: str
    category: Literal["urgent", "action", "promotion", "information"]
    action_items: list[str]
    deadline: date | None = None

MODEL = "llama3.2"

SYSTEM_PROMPT = """Classify this email.
Choose the category using these rules.
urgent: the reader must do something today or tomorrow (counted from the email's Date), or there is a serious problem such as a security risk.
action: the reader must reply or do a task, but it is due later than tomorrow or has no deadline.
information: an update the reader only needs to know, such as a confirmation, receipt or announcement. No task is required.
promotion: advertising, discounts or marketing offers.
Words like "important" or "reminder" alone do not make an email urgent.
If no task is required, it is never urgent unless there is a serious problem.
Write a one-sentence summary.
If there are no action items, return an empty list.
If there is no deadline, return null. Write deadlines as YYYY-MM-DD.
Do not invent details. Work out words like "today" and "tomorrow" from the email's Date.
Example: if the Date is 2026-03-10, "tomorrow" means 2026-03-11.
The deadline is the date the task or event is due, not the date the email was sent."""

def classify_email(email: dict) -> EmailResult:
    # the names in quotes must match the field names in your JSON
    text = f"""Sender: {email["sender"]}
            Subject: {email["subject"]}
            Date: {email["date"]}
            Body: {email["body"]}"""

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        format=EmailResult.model_json_schema(),
        options={"temperature": 0},
    )
    return EmailResult.model_validate_json(response.message.content)

results = []

for email in sample_mails:
    record = {"id": email["id"], "status": "needs_review"}

    for attempt in range(2):  # first try plus one retry
        try:
            result = classify_email(email)
            record.update(result.model_dump(mode="json"))
            record["status"] = "ok"
            break
        except Exception as error:
            print(f"{email['id']} attempt {attempt + 1} failed: {error}")

    results.append(record)
    print(f"{len(results)}/{len(sample_mails)} {email['id']}: {record['status']}")

with open("data/results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("Saved to data/results.json")