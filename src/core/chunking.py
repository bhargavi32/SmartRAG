from typing import List

def simple_chunk(text: str, max_chars: int = 1200, overlap: int = 150) -> List[str]:
    """
    Minimal & robust character-based chunker with overlap.
    Replace later with token-aware splitter if needed.
    """
    chunks: List[str] = []
    n = len(text)
    i = 0
    while i < n:
        j = min(i + max_chars, n)
        chunk = text[i:j].strip()
        if chunk:
            chunks.append(chunk)
        if j == n:
            break
        i = max(0, j - overlap)
    return chunks
