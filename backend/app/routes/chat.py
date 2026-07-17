from fastapi import APIRouter, Request

from app.config import settings
from app.models import ChatRequest, ChatResponse, SourceRef
from app.rag.pipeline import SUGGESTED_QUESTIONS
from app.safety import build_override_response, check_message
from app import session as session_store

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):
    safety_result = check_message(payload.message)

    if safety_result.needs_override_response:
        reply = build_override_response(safety_result, settings.clinic_emergency_contact)
        session_store.append_turn(payload.session_id, "user", payload.message)
        session_store.append_turn(payload.session_id, "assistant", reply)
        return ChatResponse(
            session_id=payload.session_id,
            reply=reply,
            sources=[],
            suggested_questions=SUGGESTED_QUESTIONS,
            is_safety_override=True,
        )

    history = session_store.get_history(payload.session_id)
    pipeline = request.app.state.rag_pipeline
    result = pipeline.answer(payload.message, history)

    session_store.append_turn(payload.session_id, "user", payload.message)
    session_store.append_turn(payload.session_id, "assistant", result["reply"])

    return ChatResponse(
        session_id=payload.session_id,
        reply=result["reply"],
        sources=[SourceRef(**s) for s in result["sources"]],
        suggested_questions=SUGGESTED_QUESTIONS,
        is_safety_override=False,
    )


@router.post("/reset")
def reset_session(session_id: str):
    session_store.clear_session(session_id)
    return {"status": "cleared"}
