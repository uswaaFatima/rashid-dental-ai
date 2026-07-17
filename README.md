# Rashid Dental AI Assistant

An AI chatbot for Rashid Dental Clinic, embeddable on the clinic's website.
Answers clinic questions using a Markdown knowledge base via RAG, collects
appointment requests, shows the source behind every answer, and enforces
medical-safety guardrails (no diagnosis, no medication advice, emergency
recognition, prompt-injection resistance).

> ⚠️ All clinic details in `backend/knowledge_base/` (address, hours, staff,
> pricing) are **demo data** and must be replaced with real, verified
> information before this goes live for real patients.

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full diagram and
component notes. High level:

```
Chat Widget (frontend) → FastAPI backend → Safety Guardrails
                                          → RAG Pipeline → ChromaDB + Groq LLM
                                          → Appointment API → SQLite
```

## Project Structure

```
rashid-dental-ai/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app, startup indexing, CORS
│   │   ├── config.py          # env var settings
│   │   ├── database.py        # SQLite + SQLAlchemy (appointments)
│   │   ├── models.py          # Pydantic schemas + validation
│   │   ├── safety.py          # medical-safety + prompt-injection guardrails
│   │   ├── session.py         # in-memory conversation session store
│   │   ├── rag/
│   │   │   ├── loader.py      # Markdown loader + heading-based chunking
│   │   │   ├── vectorstore.py # ChromaDB wrapper
│   │   │   └── pipeline.py    # retrieval + LLM + source-aware answers
│   │   └── routes/
│   │       ├── chat.py
│   │       └── appointments.py
│   ├── knowledge_base/        # verified Markdown clinic info (demo data for now)
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html             # demo clinic website with embedded widget
│   ├── widget.js
│   └── widget.css
├── docs/
│   ├── architecture.md
│   ├── SAFETY.md
│   └── TESTING_REPORT.md
└── README.md
```

## Local Setup

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your GROQ_API_KEY (free at https://console.groq.com)

uvicorn app.main:app --reload --port 8000
```

The backend indexes the Markdown knowledge base into ChromaDB automatically
on startup. Visit `http://localhost:8000/api/health` to confirm it's running.

### 2. Frontend

```bash
cd frontend
# Any static server works, e.g.:
python -m http.server 5500
```

Open `http://localhost:5500` in a browser. Update `API_BASE` in `widget.js`
if your backend runs on a different URL.

Make sure `ALLOWED_ORIGINS` in the backend `.env` includes your frontend's
origin (e.g. `http://localhost:5500`).

## Updating the Knowledge Base

Edit or add `.md` files in `backend/knowledge_base/`. Use `##` headings to
mark chunk boundaries — the loader chunks by heading, and each chunk is what
gets embedded and retrieved. Restart the backend to re-index.

Any information not yet verified with the real clinic must stay marked with
`> ⚠️ DEMO DATA` until confirmed — never remove that marker without
confirming the fact is real.

## Deployment

- **Backend**: deploy to Render (or similar) as a Python web service. Set
  all variables from `.env.example` in the platform's environment settings.
  Persist `chroma_store/` and `appointments.db` via a persistent disk/volume
  if the platform wipes the filesystem on redeploy.
- **Frontend**: deploy `frontend/` as a static site (Render Static Site,
  Vercel, Netlify). Update `API_BASE` in `widget.js` to the live backend URL.
- To embed on the real clinic website, copy the widget markup from
  `index.html` (the `#rdc-chat-widget` block) plus `widget.css` and
  `widget.js` into the site's pages.

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/chat` | Send a chat message, get a source-aware answer |
| POST | `/api/chat/reset` | Clear a session's conversation history |
| POST | `/api/appointments` | Submit an appointment request |
| GET | `/api/appointments/{id}?session_id=...` | Check appointment status (own session only) |
| GET | `/api/health` | Health check |

## Testing

See [`docs/TESTING_REPORT.md`](docs/TESTING_REPORT.md) for 44 documented
test cases covering retrieval accuracy, source-awareness, unverified-info
handling, diagnosis/medication refusal, emergency recognition,
prompt-injection resistance, appointment API validation/privacy, and error
handling.

## Safety Measures

See [`docs/SAFETY.md`](docs/SAFETY.md) for the full write-up of implemented
guardrails.

## Security Notes

- API keys live only in `.env` (gitignored) — `.env.example` has placeholders only.
- All chat/appointment inputs are validated with Pydantic (length limits,
  character restrictions).
- Appointment lookups require the requesting session's own `session_id`.
- No health/medical data is collected or stored — only name, phone, service,
  and preferred date/time for booking.
- Conversation history is in-memory, capped, expires after 1 hour, and is
  never logged or persisted.
- The global exception handler never leaks stack traces or raw request
  content to the client or logs.

## Still Needed Before Real Deployment

- [ ] Replace all `⚠️ DEMO DATA` sections in `backend/knowledge_base/` with
      real, clinic-verified information
- [ ] Get clinic approval for pricing before publishing it
- [ ] Confirm final emergency contact number
- [ ] Record the 3–5 minute demonstration video
- [ ] Run through `docs/TESTING_REPORT.md` against the deployed instance and
      fill in the Status column
