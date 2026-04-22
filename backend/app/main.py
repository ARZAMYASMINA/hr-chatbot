from fastapi import FastAPI
from pydantic import BaseModel

from .rag import build_or_load_index

app = FastAPI(title="HR Assistant Chatbot (Local)")

index = None

class ChatRequest(BaseModel):
    message: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(req: ChatRequest):
    global index
    if index is None:
        index = build_or_load_index()

    query_engine = index.as_query_engine(
        similarity_top_k=3,
        response_mode="compact",
    )

    # Strong instruction to the model
    prompt = (
        "You are an HR assistant. Answer ONLY using the Employee Handbook context.\n"
        "If the answer is not explicitly found in the handbook, say exactly:\n"
        "\"I can't find this information in the employee handbook.\"\n\n"
        f"Question: {req.message}"
    )

    response = query_engine.query(prompt)
    # Build citations list (file + page + snippet)
    sources = []
    for sn in getattr(response, "source_nodes", [])[:3]:
        meta = sn.node.metadata or {}

        file_name = meta.get("file_name") or meta.get("filename") or meta.get("source") or "unknown"
        page = (
            meta.get("page_label")
            or meta.get("page")
            or meta.get("page_number")
            or "?"
        )

        snippet = sn.node.get_text()
        snippet = " ".join(snippet.split())  # clean whitespace
        snippet = snippet[:300] + ("..." if len(snippet) > 300 else "")

        sources.append({
            "file": file_name,
            "page": page,
            "snippet": snippet
        })

    return {
        "answer": str(response),
        "sources": sources
    }

