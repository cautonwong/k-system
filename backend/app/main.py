from __future__ import annotations

import os
import pathlib
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .db import init_db
from .seed_math_v1 import seed_math_v1
from .routers import ai, exams, fsrs, ingest, livebook, manim, subjects

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
DOCS_INDEX = ROOT_DIR / "docs" / "index.html"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    if os.environ.get("KSYSTEM_AUTO_SEED_MATH", "true").lower() == "true":
        seed_math_v1()
    yield


app = FastAPI(
    title="k-system",
    description="一站式、多学科、AI 深度驱动的知识体系平台 (k short for knowledge)",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(subjects.router)
app.include_router(exams.router)
app.include_router(ai.router)
app.include_router(ingest.router)
app.include_router(livebook.router)
app.include_router(manim.router)
app.include_router(fsrs.router)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "k-system", "version": "0.1.0"}


@app.get("/")
def serve_home() -> FileResponse:
    return FileResponse(DOCS_INDEX, media_type="text/html; charset=utf-8")
