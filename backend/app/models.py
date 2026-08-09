from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DocumentOut(BaseModel):
    id: str
    filename: str
    upload_date: datetime
    char_count: int
    summary: Optional[str] = None
    preview: str


class DocumentDetail(DocumentOut):
    extracted_text: str


class SummarizeResponse(BaseModel):
    document_id: str
    summary: str


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    document_id: str
    question: str
    answer: str


class SearchResult(BaseModel):
    id: str
    filename: str
    snippet: str
    score: float


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
