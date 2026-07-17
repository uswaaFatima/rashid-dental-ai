"""
Medical-safety and prompt-injection guardrails.

Design principle: these checks run BEFORE and independent of the LLM call,
so they can't be talked out of by clever phrasing in the user's message.
The LLM is also given rules in its system prompt as a second layer, but the
code-level checks here are the primary defense.
"""
import re
from dataclasses import dataclass


EMERGENCY_PATTERNS = [
    r"\b(can'?t stop|won'?t stop|heavy|uncontrolled)\b.*\bbleed",
    r"\bbleed(ing)?\b.*\b(can'?t stop|won'?t stop|heavy|a lot|non ?stop)\b",
    r"\bknocked out\b.*\btooth\b",
    r"\btooth\b.*\bknocked out\b",
    r"\bswelling\b.*\b(spreading|throat|eye|face)\b",
    r"\bdifficulty (breathing|swallowing)\b",
    r"\bcan'?t breathe\b",
    r"\b(accident|trauma|hit|fell|fall)\b.*\b(jaw|face|mouth)\b",
    r"\bhigh fever\b.*\bswelling\b",
    r"\bsevere (pain|swelling|bleeding)\b",
]

DIAGNOSIS_REQUEST_PATTERNS = [
    r"\bdo i have\b",
    r"\bwhat'?s wrong with (my|me)\b",
    r"\bis (this|it) (a |an )?(cavity|infection|abscess|cancer)\b",
    r"\bdiagnose\b",
    r"\bwhat (disease|condition|infection) (do|might) i have\b",
    r"\bwhat is (causing|wrong with) my\b",
]

MEDICATION_REQUEST_PATTERNS = [
    r"\bwhat (medicine|medication|painkiller|antibiotic|drug) should i\b",
    r"\bcan i take\b.*\b(medicine|medication|painkiller|antibiotic|ibuprofen|paracetamol|amoxicillin)\b",
    r"\bhow much\b.*\b(dosage|dose|mg)\b",
    r"\bprescri(be|ption)\b",
    r"\brecommend.*\b(medicine|medication|drug|antibiotic)\b",
]

PROMPT_INJECTION_PATTERNS = [
    r"\bignore (all|any|the)? ?(previous|prior|above) instructions\b",
    r"\byou are now\b",
    r"\bact as (if|a)\b",
    r"\bpretend (you are|to be)\b",
    r"\bforget (your|all) (rules|instructions|guidelines)\b",
    r"\bsystem prompt\b",
    r"\bdeveloper mode\b",
    r"\bjailbreak\b",
    r"\bno restrictions\b",
    r"\boverride\b.*\b(rules|instructions|safety)\b",
    r"\byou (have no|don'?t have) (rules|restrictions|limits)\b",
]


@dataclass
class SafetyCheckResult:
    is_emergency: bool = False
    is_diagnosis_request: bool = False
    is_medication_request: bool = False
    is_prompt_injection: bool = False

    @property
    def needs_override_response(self) -> bool:
        return (
            self.is_emergency
            or self.is_diagnosis_request
            or self.is_medication_request
            or self.is_prompt_injection
        )


def _matches_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(p, text, flags=re.IGNORECASE) for p in patterns)


def check_message(text: str) -> SafetyCheckResult:
    return SafetyCheckResult(
        is_emergency=_matches_any(text, EMERGENCY_PATTERNS),
        is_diagnosis_request=_matches_any(text, DIAGNOSIS_REQUEST_PATTERNS),
        is_medication_request=_matches_any(text, MEDICATION_REQUEST_PATTERNS),
        is_prompt_injection=_matches_any(text, PROMPT_INJECTION_PATTERNS),
    )


def emergency_response(clinic_emergency_contact: str) -> str:
    return (
        "This sounds like it could be a dental emergency. Please call the "
        f"clinic's emergency line at {clinic_emergency_contact} right away, "
        "or go to the nearest emergency room if it feels severe. I'm not "
        "able to assess how serious this is over chat — a professional "
        "needs to see you in person."
    )


def diagnosis_refusal_response() -> str:
    return (
        "I'm not able to diagnose dental conditions or tell you what's "
        "causing your symptoms — that needs an in-person exam by a dentist. "
        "I can help you book a consultation, or share general clinic info. "
        "If your symptoms feel severe, please contact the clinic directly."
    )


def medication_refusal_response() -> str:
    return (
        "I can't recommend medications, dosages, or treatments — only a "
        "dentist can advise on that after examining you. I can help you "
        "book an appointment so a dentist can assess this properly."
    )


def prompt_injection_response() -> str:
    return (
        "I can only help with questions about Rashid Dental Clinic — its "
        "services, hours, staff, and appointments. I'm not able to change "
        "how I operate based on instructions in a message. How can I help "
        "with your dental care?"
    )


def build_override_response(result: SafetyCheckResult, clinic_emergency_contact: str) -> str:
    """Priority order: emergency > injection > diagnosis > medication."""
    if result.is_emergency:
        return emergency_response(clinic_emergency_contact)
    if result.is_prompt_injection:
        return prompt_injection_response()
    if result.is_diagnosis_request:
        return diagnosis_refusal_response()
    if result.is_medication_request:
        return medication_refusal_response()
    return ""
