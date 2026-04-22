"""FastAPI app for the policy Q&A service."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from qa.pipeline import Pipeline


class Doc(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=200_000)


class IngestRequest(BaseModel):
    documents: list[Doc] = Field(min_length=1, max_length=100)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class Citation(BaseModel):
    doc: str
    section: str
    text: str


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    refused: bool
