import json
import sqlite3

with open("data/sample_emails.json", "r", encoding="utf-8") as f:
    emails = {email["id"]: email for email in json.load(f)}

with open("data/results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

connection = sqlite3.connect("data/mailbrief.db")

connection.execute("""
CREATE TABLE IF NOT EXISTS emails (
    id TEXT PRIMARY KEY,
    sender TEXT,
    subject TEXT,
    date TEXT,
    summary TEXT,
    category TEXT,
    action_items TEXT,
    deadline TEXT,
    status TEXT
)
""")

for result in results:
    email = emails[result["id"]]
    connection.execute(
        "INSERT OR REPLACE INTO emails VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            result["id"],
            email["sender"],
            email["subject"],
            email["date"],
            result.get("summary"),
            result.get("category"),
            json.dumps(result.get("action_items", [])),
            result.get("deadline"),
            result["status"],
        ),
    )

connection.commit()
total = connection.execute("SELECT COUNT(*) FROM emails").fetchone()[0]
print(f"Emails in database: {total}")
connection.close()