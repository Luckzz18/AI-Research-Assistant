const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function handle(res) {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${BASE_URL}/api/documents/upload`, {
    method: "POST",
    body: formData,
  });
  return handle(res);
}

export async function listDocuments() {
  const res = await fetch(`${BASE_URL}/api/documents`);
  return handle(res);
}

export async function getDocument(id) {
  const res = await fetch(`${BASE_URL}/api/documents/${id}`);
  return handle(res);
}

export async function deleteDocument(id) {
  const res = await fetch(`${BASE_URL}/api/documents/${id}`, {
    method: "DELETE",
  });
  return handle(res);
}

export async function summarizeDocument(id) {
  const res = await fetch(`${BASE_URL}/api/documents/${id}/summarize`, {
    method: "POST",
  });
  return handle(res);
}

export async function askDocument(id, question) {
  const res = await fetch(`${BASE_URL}/api/documents/${id}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  return handle(res);
}

export async function searchDocuments(q) {
  const res = await fetch(`${BASE_URL}/api/search?q=${encodeURIComponent(q)}`);
  return handle(res);
}
