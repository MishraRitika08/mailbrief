import json

with open("data/sample_emails.json", "r", encoding="utf-8") as f:
    emails = json.load(f)

with open("data/results.json", "r", encoding="utf-8") as f:
    results = {r["id"]: r for r in json.load(f)}


def score(name, group, show_mistakes):
    if not group:
        print(f"{name}: no emails")
        return

    mistakes = []
    for email in group:
        predicted = results[email["id"]].get("category", "needs_review")
        if predicted != email["category"]:
            mistakes.append((email["id"], email["category"], predicted))

    correct = len(group) - len(mistakes)
    print(f"{name}: {correct}/{len(group)} correct ({correct / len(group):.0%})")

    if show_mistakes:
        for email_id, expected, predicted in mistakes:
            print(f"  {email_id}: expected {expected}, got {predicted}")


score("Development", [e for e in emails if not e.get("is_test")], True)
score("Test", [e for e in emails if e.get("is_test")], False)
score("All", emails, False)