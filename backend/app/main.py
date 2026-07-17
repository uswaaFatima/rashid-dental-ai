import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db
from app.rag.pipeline import RagPipeline
from app.rag.vectorstore import VectorStore
from app.routes import appointments, chat

# IMPORTANT: never log raw chat message content (may contain personal info).
# Only log high-level events. See safety_rules.md.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rashid_dental_ai")

app = FastAPI(title="Rashid Dental AI Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()
    vector_store = VectorStore(
        chroma_dir=settings.chroma_dir,
        kb_dir=settings.kb_dir,
        embedding_model=settings.embedding_model,
    )
    chunk_count = vector_store.rebuild()
    logger.info(f"Indexed {chunk_count} knowledge-base chunks.")
    app.state.rag_pipeline = RagPipeline(vector_store)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.url.path}: {type(exc).__name__}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Something went wrong. Please try again shortly."},
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(chat.router)
app.include_router(appointments.router)
