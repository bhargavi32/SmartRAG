from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import List, Dict, Any
from .core.settings import settings
from .core.generation import generate_answer
from .ingest.ingest import load_pdf_from_filelike, load_url, make_docs, ids_for
from .vector.base import VectorStore
from .vector.chroma_store import ChromaDB
from .vector.pinecone_store import PineconeDB

app = FastAPI(title="RAGWorks", version="0.1.0")

def _store() -> VectorStore:
    if settings.VECTOR_BACKEND.lower() == "pinecone":
        if not settings.PINECONE_API_KEY:
            raise HTTPException(status_code=500, detail="Pinecone selected but PINECONE_API_KEY not set")
        return PineconeDB()
    return ChromaDB()

@app.get("/health")
async def health():
    return {"ok": True, "vector_backend": settings.VECTOR_BACKEND}

@app.post("/ingest/pdf")
async def ingest_pdf(file: UploadFile = File(...), source: str = Form(None)):
    try:
        print(f"Processing PDF: {file.filename}, content_type: {file.content_type}")
        raw = load_pdf_from_filelike(file.file)
        print(f"Extracted text length: {len(raw)}")
        
        chunks, metas = make_docs(raw, source or file.filename)
        print(f"Created {len(chunks)} chunks")
        
        if not chunks:
            return {"ok": False, "error": "No content extracted from PDF", "ingested": 0}
        
        store = _store()
        print(f"Created store: {type(store).__name__}")
        
        ids = ids_for(chunks)
        print(f"Generated {len(ids)} IDs")
        
        store.upsert(ids, chunks, metas)
        print("Upsert completed successfully")
        
        return {"ok": True, "ingested": len(chunks), "source": source or file.filename}
    except Exception as e:
        print(f"Error in ingest_pdf: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@app.post("/ingest/url")
async def ingest_url(url: str):
    raw = load_url(url)
    chunks, metas = make_docs(raw, url)
    store = _store()
    store.upsert(ids_for(chunks), chunks, metas)
    return {"ok": True, "ingested": len(chunks), "source": url}

@app.get("/query")
async def query(q: str, top_k: int = 5, raw: bool = False):
    """
    Query the RAG system and get an answer.
    
    Args:
        q: The question to ask
        top_k: Number of chunks to retrieve (default: 5)
        raw: If True, return raw contexts; if False, return generated answer (default: False)
    """
    results = _store().query(q, top_k=top_k)
    
    if raw:
        # Return raw contexts (original behavior)
        return {"query": q, "contexts": results}
    else:
        # Generate a comprehensive answer from contexts
        answer_data = generate_answer(q, results)
        return {
            "query": q,
            "answer": answer_data["answer"],
            "method": answer_data["method"],
            "sources": answer_data.get("sources", []),
            "num_chunks_used": len(results)
            # Removed contexts to give clean single answer
        }
