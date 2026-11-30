# MailBrief: Local AI Email Triage

MailBrief uses a local LLM to classify and summarize emails, then shows urgent ones first in a dashboard. It currently runs on sample emails.

## Features

- Classifies emails as `urgent`, `action`, `information` or `promotion`
- Extracts a summary, action items and deadline
- Validates model output with Pydantic and retries once on failure
- Stores results in SQLite, using the email ID to prevent duplicates
- Shows category counts, filters and deadlines in a Streamlit dashboard
- Measures category accuracy on development and test emails

## Dashboard

![MailBrief dashboard](screenshots/image.png)

## How it works

```mermaid
flowchart LR
    A[sample_emails.json] --> B[classify.py<br>Ollama + Pydantic]
    B --> C[results.json]
    C --> D[store.py]
    A --> D
    D --> E[(SQLite)]
    E --> F[app.py<br>Streamlit]
    C --> G[evaluate.py]
    A --> G
```

## Tech stack

Python, Ollama (Llama 3.2), Pydantic, SQLite, pandas, Streamlit

## Setup

You need Python 3.10 or later and [Ollama](https://ollama.com) installed and running.

```bash
git clone https://github.com/MishraRitika08/mailbrief.git
cd mailbrief
python -m venv .venv
```

Activate the environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the packages and download the model:

```bash
pip install ollama pydantic pandas streamlit
ollama pull llama3.2
```

## Usage

Run these from the project folder:

```bash
python classify.py     # classify the sample emails
python store.py        # save results to SQLite
python evaluate.py     # measure accuracy
streamlit run app.py   # open the dashboard
```

## Results

| Set | Emails | Initial prompt | Refined prompt |
|---|---|---|---|
| Development | 21 | 76% (16/21) | 95% (20/21) |
| Test | 9 | 56% (5/9) | 67% (6/9) |

The prompt was refined using development-set mistakes, mainly emails wrongly marked `urgent`. These scores measure categories only, not summaries or deadlines.

## Limitations

- The test set is very small and has no `information` examples.
- The gap between development and test scores suggests the prompt does not generalize well yet.
- Relative dates such as "tomorrow" can produce wrong deadlines.
- It does not connect to a live mailbox.

## Next steps

- Build a larger, balanced test set
- Check relative dates in Python
- Fetch today's emails from Gmail
- Add chat over stored emails
- Run the report automatically each morning
