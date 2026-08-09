import os
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower()

# Keep prompts within a safe context budget for the free/cheap tiers of either API
MAX_CONTEXT_CHARS = 12000


def _truncate(text: str) -> str:
    return text[:MAX_CONTEXT_CHARS]


def _call_openai(prompt: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    return resp.choices[0].message.content.strip()


def _call_gemini(prompt: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-3.6-flash")
    resp = model.generate_content(prompt)
    return resp.text.strip()


def _call_llm(prompt: str) -> str:
    if PROVIDER == "openai":
        return _call_openai(prompt)
    return _call_gemini(prompt)


def summarize_text(text: str) -> str:
    prompt = (
        "Summarize the following document in 4-6 concise bullet points, "
        "capturing the key ideas, findings, and conclusions. "
        "Do not add information that isn't in the text.\n\n"
        f"DOCUMENT:\n{_truncate(text)}"
    )
    return _call_llm(prompt)


def answer_question(context: str, question: str) -> str:
    prompt = (
        "You are a research assistant. Answer the question using ONLY the "
        "context below. If the answer isn't in the context, say so clearly.\n\n"
        f"CONTEXT:\n{_truncate(context)}\n\n"
        f"QUESTION: {question}\n\nANSWER:"
    )
    return _call_llm(prompt)
