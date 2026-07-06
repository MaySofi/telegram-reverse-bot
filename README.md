# Telegram College Assistant Bot

A Telegram bot built as a staged technical assignment, evolving from a simple reverse-text bot into an AI-powered college assistant backed by PostgreSQL student data.

## At a Glance

- **Telegram bot:** `@may_reverse_072026_bot`
- **Current version:** Stage C
- **AI:** GPT-5 Nano via the college Student Responses API
- **Backend:** Python, FastAPI
- **Database:** PostgreSQL
- **Deployment:** Render
- **Conversation continuity:** Responses API `previous_response_id`

### Stage Snapshots

| Stage | Functionality | Git Tag |
|---|---|---|
| A | Reverses every incoming message | `stage-a` |
| B | Generates AI responses | `stage-b` |
| C | Student-aware college assistant backed by PostgreSQL | `stage-c` |

> The same bot and repository are used throughout all stages. Each completed stage is preserved using a Git tag.

## How It Works

```text
Telegram
   ↓
FastAPI Webhook
   ↓
User Identification by Phone Number
   ↓
PostgreSQL Student Data
   ↓
Student Context
   ↓
Responses API
   ↓
Natural-Language Response
   ↓
Telegram
```

A new user is asked to provide a phone number, either manually or using Telegram's contact-sharing button.

Once a matching student is found, the bot retrieves fresh student information from PostgreSQL and provides it to the AI as authoritative context.

The AI is responsible for understanding the user's question and generating a natural-language response. PostgreSQL remains the source of truth for student facts.

## Project Stages

### Stage A — Reverse Bot

The bot receives Telegram messages through a FastAPI webhook and replies with the incoming text reversed.

### Stage B — AI Responses

The reverse-text behavior was replaced with GPT-5 Nano responses using the college Student API.

AI response handling validates the response status and output before sending content back to Telegram.

### Stage C — Student-Aware College Assistant

The bot identifies students by phone number and retrieves their college information from PostgreSQL.

The assistant can answer questions about student details, course enrollments, grades, active discounts, and tuition balance.

It maintains conversational continuity using `previous_response_id` and refuses questions outside the college domain.

## Key Design Decisions

### PostgreSQL as the Source of Truth

The AI never calculates or invents student facts.

Student information is retrieved from PostgreSQL before every AI request and supplied as authoritative context. The assistant is explicitly instructed not to contradict this data.

This ensures that changes in the database are reflected in future responses instead of relying on previously generated AI answers.

### Tuition Balance

The bot does not reimplement tuition or discount calculations in Python.

The database already calculates course pricing and applies active discounts when tuition transactions are created. Therefore, the current student balance is derived directly from the tuition transaction ledger.

This avoids duplicating financial business logic and keeps the database as the financial source of truth.

### Phone Number Identification

Users may enter a phone number manually or use Telegram's contact-sharing button.

Phone numbers are normalized before lookup so international and local Israeli formats can be matched against the stored database format.

The database, rather than external telecom metadata, determines whether a phone number belongs to a student. This is important because the assignment uses fictitious test data.

### AI Scope and Boundaries

The model is restricted to college-related questions and student college information.

For out-of-scope requests, it returns a short refusal instead of answering from general model knowledge.

No external AI tools or web search are enabled.

### Conversation State

The bot stores the identified phone number and latest `previous_response_id` in a lightweight in-memory session keyed by Telegram user ID.

This keeps the implementation small and sufficient for the assignment. A process restart clears the session, in which case the user is asked to identify again.

### Fresh Data vs. Conversation History

`previous_response_id` is used for conversational continuity, while student data is reloaded from PostgreSQL for every question.

Conversation history helps the model understand follow-up questions. Fresh database context ensures factual answers are based on the current college records.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Environment Variables

Create a local `.env` file with:

```env
BOT_TOKEN=
STUDENT_API_KEY=
DATABASE_URL=
```

Secrets and database credentials are not committed to the repository.