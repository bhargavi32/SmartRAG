import uuid
import requests
from typing import List, Dict, Tuple
from pypdf import PdfReader
from bs4 import BeautifulSoup
from ..core.chunking import simple_chunk

def load_pdf_from_filelike(file_like) -> str:
    reader = PdfReader(file_like)
    return "\n".join([(p.extract_text() or "") for p in reader.pages])

def load_url(url: str) -> str:
    html = requests.get(url, timeout=20).text
    soup = BeautifulSoup(html, "lxml")
    return soup.get_text(" ", strip=True)

def make_docs(raw_text: str, source: str, max_chars=1200, overlap=150) -> Tuple[List[str], List[Dict]]:
    chunks = simple_chunk(raw_text, max_chars, overlap)
    metas = [{"source": source, "chunk": i} for i in range(len(chunks))]
    return chunks, metas

def ids_for(chunks: List[str]) -> List[str]:
    return [str(uuid.uuid4()) for _ in chunks]
