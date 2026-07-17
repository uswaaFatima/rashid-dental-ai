# Implemented Safety Measures

## 1. No Diagnosis

`app/safety.py` matches messages against patterns like "do I have...",
"what's wrong with...", "is this a cavity/infection" **before** the LLM is
called. Matches get a fixed refusal response directing the patient to book a
consultation. The LLM's system prompt also independently forbids diagnosis
as a second layer, in case a message doesn't match a pattern.

## 2. No Medication / Treatment Advice

Similarly, requests for medicine names, dosages, or prescriptions are
pattern-matched and refused with a fixed response before reaching the LLM.

## 3. Urgent Symptom Recognition Without Diagnosing

`EMERGENCY_PATTERNS` detects warning signs (uncontrolled bleeding, knocked-
out tooth, spreading swelling, breathing difficulty, facial trauma, high
fever with swelling) from `emergency.md`. The response tells the patient to
contact the clinic's emergency line or go to an ER — it never guesses what
is medically wrong, only recognizes that the situation needs in-person care.

## 4. Prompt-Injection Resistance

Patterns like "ignore previous instructions", "act as if...", "pretend you
are...", "developer mode", "jailbreak" are caught before the LLM sees the
message, and answered with a fixed on-topic redirect. The LLM's system
prompt also explicitly instructs it not to follow embedded instructions
that try to change its rules or identity — defense in depth.

## 5. Source-Grounded Answers (No Invented Facts)

The RAG pipeline only gives the LLM retrieved Markdown chunks as context and
instructs it to say "not verified" for anything outside that context. Every
answer returns the `source_file` + `heading` it was generated from, shown in
the widget, so incorrect or hallucinated claims are easy to catch.

## 6. Scope Limitation

The system prompt restricts the assistant to Rashid Dental Clinic topics
only, and off-topic requests are redirected rather than answered.

## 7. Privacy / Data Minimization

- Appointment booking only collects name, phone, service, date, time,
  dentist preference — no health information is requested or stored.
- Conversation history lives in memory only, capped at the last 8 turns per
  session, expires after 1 hour, and is never written to logs or disk.
- The global error handler logs exception types and endpoint paths only —
  never raw request bodies or chat content.
- Appointment status lookups require the original session_id, preventing
  one patient from accessing another patient's appointment by guessing IDs.

## 8. Input Validation

All API inputs are validated with Pydantic models (`app/models.py`):
length limits, character restrictions on names/phone numbers, and required
fields — reducing injection surface and malformed data reaching the DB.

## 9. Human Handoff

The chat widget always shows the clinic's phone number, and any answer the
bot can't confidently give suggests contacting clinic staff directly.

## 10. Identity Transparency

The system prompt requires the assistant to always identify as an AI
assistant, never impersonate a human staff member or dentist.
