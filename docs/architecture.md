# Architecture

```mermaid
flowchart TD
    U[Website Visitor] -->|types message| W[Chat Widget<br/>HTML/CSS/JS]
    W -->|POST /api/chat| API[FastAPI Backend]

    API --> SAFE{Safety Guardrails<br/>app/safety.py}
    SAFE -->|emergency / diagnosis /<br/>medication / injection| OVR[Override Response<br/>no LLM call]
    OVR --> W

    SAFE -->|safe query| SESS[Session Store<br/>app/session.py]
    SESS --> RAG[RAG Pipeline<br/>app/rag/pipeline.py]

    RAG --> VDB[(ChromaDB<br/>Vector Store)]
    VDB -->|top-k chunks + source refs| RAG

    KB[Markdown Knowledge Base] -->|heading-based chunking<br/>app/rag/loader.py| VDB

    RAG -->|context + system rules + history| LLM[Groq LLM<br/>Llama 3.3 70B]
    LLM -->|answer| RAG
    RAG -->|reply + sources| API
    API --> W

    W -->|POST /api/appointments| AAPI[Appointment API<br/>app/routes/appointments.py]
    AAPI --> DB[(SQLite<br/>appointments.db)]

    style OVR fill:#fde68a
    style SAFE fill:#fecaca
```

## Component Notes

- **Safety guardrails run before the LLM is called.** Emergency symptoms,
  diagnosis requests, medication requests, and prompt-injection attempts are
  caught by regex-based checks in `app/safety.py` and answered with a fixed,
  pre-written response — the LLM is never given a chance to be talked out of
  the rules for these cases.
- **Knowledge base is re-indexed on every backend startup**, so editing a
  `.md` file and restarting the server is enough to update what the bot knows.
- **Sources are returned with every RAG answer** (`source_file` + `heading`),
  so the widget can show exactly which knowledge-base section the answer
  came from.
- **Sessions are in-memory** with a 1-hour TTL and capped history length —
  no conversation content is persisted to disk or logged.
- **Appointment lookups require the requesting session_id**, so one patient
  cannot query another patient's appointment by guessing an ID.
