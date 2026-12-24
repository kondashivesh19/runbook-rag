"""Serve the indexed handbook with a typed HTTP endpoint."""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from retrieval import HandbookIndex

app = FastAPI(title="Runbook RAG", version="1.0.0")
index = HandbookIndex()


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500, pattern=r"\S")


class Citation(BaseModel):
    reference: str
    heading: str
    retrieval_score: float


class Answer(BaseModel):
    status: Literal["answered", "insufficient_evidence"]
    answer: str | None
    citations: list[Citation]


@app.get("/health")
def health():
    return {"status": "ready", "sections": len(index.passages)}


@app.post("/ask", response_model=Answer)
def ask(payload: Question):
    return index.answer(payload.question)
