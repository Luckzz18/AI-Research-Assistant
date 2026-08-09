import os
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.database import documents_collection, init_indexes
from app.pdf_utils import extract_text_from_pdf
from app.llm_service import summarize_text, answer_question
from app.models import (
    DocumentOut,
    DocumentDetail,
    SummarizeResponse,
    AskRequest,
    AskResponse,
    SearchResponse,
    SearchResult,
)

load_dotenv()

app = FastAPI(title="AI-Powered Research Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await init_indexes()


def _oid(id_str: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail="Invalid document id")


def _to_out(doc: dict) -> DocumentOut:
    text = doc.get("extracted_text", "")
    return DocumentOut(
        id=str(doc["_id"]),
        filename=doc["filename"],
        upload_date=doc["created_at"],
        char_count=len(text),
        summary=doc.get("summary"),
        preview=text[:300],
    )


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/documents/upload", response_model=DocumentOut)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = await file.read()
    text = extract_text_from_pdf(file_bytes)
    if not text:
        raise HTTPException(
            status_code=422, detail="Could not extract text from this PDF"
        )

    doc = {
        "filename": file.filename,
        "extracted_text": text,
        "summary": None,
        "created_at": datetime.now(timezone.utc),
    }
    result = await documents_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _to_out(doc)


@app.get("/api/documents", response_model=list[DocumentOut])
async def list_documents():
    docs = []
    cursor = documents_collection.find().sort("created_at", -1)
    async for doc in cursor:
        docs.append(_to_out(doc))
    return docs


@app.get("/api/documents/{doc_id}", response_model=DocumentDetail)
async def get_document(doc_id: str):
    doc = await documents_collection.find_one({"_id": _oid(doc_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    base = _to_out(doc)
    return DocumentDetail(**base.model_dump(), extracted_text=doc["extracted_text"])


@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: str):
    result = await documents_collection.delete_one({"_id": _oid(doc_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"deleted": True}


@app.post("/api/documents/{doc_id}/summarize", response_model=SummarizeResponse)
async def summarize_document(doc_id: str):
    doc = await documents_collection.find_one({"_id": _oid(doc_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    summary = summarize_text(doc["extracted_text"])
    await documents_collection.update_one(
        {"_id": doc["_id"]}, {"$set": {"summary": summary}}
    )
    return SummarizeResponse(document_id=doc_id, summary=summary)


@app.post("/api/documents/{doc_id}/ask", response_model=AskResponse)
async def ask_document(doc_id: str, body: AskRequest):
    doc = await documents_collection.find_one({"_id": _oid(doc_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    answer = answer_question(doc["extracted_text"], body.question)
    return AskResponse(document_id=doc_id, question=body.question, answer=answer)


@app.get("/api/search", response_model=SearchResponse)
async def search_documents(q: str = Query(..., min_length=1)):
    cursor = (
        documents_collection.find(
            {"$text": {"$search": q}}, {"score": {"$meta": "textScore"}}
        )
        .sort([("score", {"$meta": "textScore"})])
        .limit(10)
    )
    results = []
    async for doc in cursor:
        text = doc.get("extracted_text", "")
        idx = text.lower().find(q.lower())
        snippet = text[max(0, idx - 80) : idx + 200] if idx >= 0 else text[:200]
        results.append(
            SearchResult(
                id=str(doc["_id"]),
                filename=doc["filename"],
                snippet=snippet.strip(),
                score=doc.get("score", 0.0),
            )
        )
    return SearchResponse(query=q, results=results)
