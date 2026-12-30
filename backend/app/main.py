from __future__ import annotations

import logging
import os
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import data as data_api
from app.api.analytics import router as analytics_router
from app.api.forecast import router as forecast_router
from app.core.logging import new_request_id, request_id_var, setup_logging

setup_logging()
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Chat router: lightweight (httpx + Groq/Ollama). Always try to load.
# ---------------------------------------------------------------------------
_chat_available = False
try:
    from app.api.chat import router as chat_router
    _chat_available = True
except Exception as exc:  # pragma: no cover
    logger.warning("Chat module unavailable: %s", exc)
    chat_router = None

# ---------------------------------------------------------------------------
# Documents (RAG) router: heavy (sentence-transformers, torch, faiss).
# Render free tier (512MB) pe OOM ho jata hai, isliye RENDER=true pe skip.
# Local pe load hoga (RENDER env var nahi hota).
# ---------------------------------------------------------------------------
_documents_available = False
if os.environ.get("RENDER") != "true":
    try:
        from app.api.documents import router as documents_router
        _documents_available = True
    except Exception as exc:  # pragma: no cover
        logger.warning("Documents/RAG module unavailable: %s", exc)
        documents_router = None
else:
    logger.info("Skipping documents router on Render (memory constraint)")
    documents_router = None


app = FastAPI(
    title="ShopAI API",
    description="Your AI Business Partner for small retail shops",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://shopai-frontend-hkgp.onrender.com",
        "https://shopai-backend-zlrp.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    rid = new_request_id()
    request_id_var.set(rid)
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal error", "request_id": rid},
        )
    elapsed = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s -> %s (%.1fms) rid=%s",
        request.method,
        request.url.path,
        response.status_code,
        elapsed,
        rid,
    )
    response.headers["X-Request-ID"] = rid
    return response


@app.on_event("startup")
def _auto_train_forecast():
    """
    Train forecast model on startup if none exists.
    Render free tier pe ephemeral filesystem hai — har restart pe model gayab.
    Startup pe auto-train karo (agar data hai to).
    """
    from app.ml.predict import find_latest_model

    if find_latest_model() is not None:
        return

    try:
        from app.db.session import SessionLocal
        from app.api.forecast import _load_sales_df
        from app.ml.forecast import train_forecast

        with SessionLocal() as db:
            df = _load_sales_df(db)
            if not df.empty:
                train_forecast(df)
                logger.info("Auto-trained forecast model on startup")
    except Exception as exc:
        logger.warning("Auto-train failed: %s", exc)


@app.get("/")
def root():
    return {
        "app": "ShopAI",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


# Core routers (always available)
app.include_router(analytics_router)
app.include_router(forecast_router)
app.include_router(data_api.router, prefix="/data", tags=["Data"])

# Chat — always load if possible (Groq/Ollama, lightweight)
if _chat_available:
    app.include_router(chat_router)

# Documents/RAG — sirf local pe (Render pe skip)
if _documents_available:
    app.include_router(documents_router)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "app": "ShopAI",
        "chat_available": _chat_available,
        "rag_available": _documents_available,
    }