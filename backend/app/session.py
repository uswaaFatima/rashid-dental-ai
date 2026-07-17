"""
Simple in-memory session store for conversation context.

Keeps only role+content pairs (no PII beyond what the user types in chat),
capped in length, and never logged to disk — see safety_rules.md
(avoid storing unnecessary personal data / avoid logging sensitive content).

For a production deployment with multiple server instances, swap this for
Redis; the interface (get/append/clear) stays the same.
"""
import time

MAX_TURNS = 8
SESSION_TTL_SECONDS = 60 * 60  # 1 hour

_sessions: dict[str, dict] = {}


def _prune_expired():
    now = time.time()
    expired = [sid for sid, s in _sessions.items() if now - s["last_seen"] > SESSION_TTL_SECONDS]
    for sid in expired:
        _sessions.pop(sid, None)


def get_history(session_id: str) -> list[dict]:
    _prune_expired()
    session = _sessions.get(session_id)
    return session["turns"] if session else []


def append_turn(session_id: str, role: str, content: str):
    _prune_expired()
    session = _sessions.setdefault(session_id, {"turns": [], "last_seen": time.time()})
    session["turns"].append({"role": role, "content": content})
    session["turns"] = session["turns"][-MAX_TURNS:]
    session["last_seen"] = time.time()


def clear_session(session_id: str):
    _sessions.pop(session_id, None)
