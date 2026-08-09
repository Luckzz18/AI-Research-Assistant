# AI-Powered Research Assistant

Full-stack app: React.js + FastAPI + MongoDB + OpenAI/Gemini for AI document
analysis (upload PDFs, get summaries, ask questions, full-text search).

## 1. Setup (do this first, ~20 min)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # then fill in your MongoDB URL + API key
uvicorn app.main:app --reload --port 8000
```

- **MongoDB**: easiest is a free [MongoDB Atlas](https://www.mongodb.com/atlas) cluster
  — copy the connection string into `MONGODB_URL` in `.env`. Or run locally with
  `docker run -d -p 27017:27017 mongo`.
- **LLM key**: get a free Gemini key at https://aistudio.google.com/apikey (fast,
  free tier is generous — good for a 1-day demo) or an OpenAI key if you prefer.
  Set `LLM_PROVIDER=gemini` or `openai` in `.env` to match.

Visit http://localhost:8000/docs to confirm the API is up (auto-generated Swagger UI).

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Visit http://localhost:5173.

## 2. How it's built (matches your resume bullets)

| Bullet | Where |
|---|---|
| Full-stack app w/ React, FastAPI, MongoDB | `backend/app/main.py`, `frontend/src/App.jsx` |
| LLM integration for summarization, search, QA | `backend/app/llm_service.py` |
| Secure REST APIs + responsive React UI | `backend/app/main.py` routes, `frontend/src/components/` |
| MongoDB schemas for storage/retrieval at scale | `backend/app/database.py` (text index for search) |

## 3. Suggested 1-day timeline

- **Hr 1** — Get backend + MongoDB running, confirm `/docs` works, test upload
  with a sample PDF via Swagger UI.
- **Hr 2** — Get frontend running, connect to backend, confirm upload → list →
  view flow works end-to-end.
- **Hr 3-4** — Polish: summarize button, ask-a-question flow, search bar. This
  is where you can hand off UI polish/extra components to **Antigravity** or
  Claude Code while you focus on testing the AI responses and fixing edge cases
  (empty PDFs, huge PDFs, bad questions).
- **Hr 5** — Add a couple of nice-to-haves if time allows: loading skeletons,
  delete confirmation, multi-file upload.
- **Hr 6** — Deploy (see below) + write your README/demo script + take
  screenshots/GIF for your portfolio or resume link.
- **Buffer** — Leave the last stretch for bug fixes, not new features.

## 4. Fast free deployment (optional, for a live demo link)

- **Backend**: [Render](https://render.com) free web service (point at
  `backend/`, start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`).
- **Frontend**: [Vercel](https://vercel.com) or [Netlify](https://netlify.com),
  point at `frontend/`, set `VITE_API_URL` env var to your Render backend URL.
- **MongoDB**: Atlas free tier (M0).

## 5. Where to extend if you have extra time

- Semantic search with embeddings (store vectors in MongoDB Atlas Vector Search)
  instead of plain text search.
- Multi-document Q&A (ask across all uploaded docs, not just one).
- Auth (so each user only sees their own documents).
- Chat history persistence (there's already a `chats_collection` stub in
  `database.py` you can wire up).
