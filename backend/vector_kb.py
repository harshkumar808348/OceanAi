import os
import json
from typing import List, Dict, Any

import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

from .utils import DATA_DIR

MODEL_NAME = 'all-MiniLM-L6-v2'
INDEX_PATH = os.path.join(DATA_DIR, 'vector_index.faiss')
META_PATH = os.path.join(DATA_DIR, 'vector_meta.json')


def _gather_texts(docs_dir: str) -> List[Dict[str, Any]]:
    """Walk docs_dir and return list of {'id', 'text', 'source'} chunks."""
    chunks = []
    cid = 0
    for root, _, files in os.walk(docs_dir):
        for fn in files:
            low = fn.lower()
            if not low.endswith(('.md', '.txt', '.html', '.htm', '.pdf')):
                continue
            path = os.path.join(root, fn)
            try:
                if low.endswith('.pdf'):
                    # lazy import here to avoid hard requirement until used
                    import fitz
                    doc = fitz.open(path)
                    text = '\n'.join(page.get_text() for page in doc)
                else:
                    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                        text = f.read()
            except Exception:
                continue

            # simple chunking by sentences/approx length
            parts = [p.strip() for p in text.split('\n') if p.strip()]
            cur = ''
            for p in parts:
                if len(cur) + len(p) < 800:
                    cur = (cur + ' ' + p).strip()
                else:
                    if len(cur) > 50:
                        chunks.append({'id': f'c{cid}', 'text': cur, 'source': os.path.relpath(path, docs_dir)})
                        cid += 1
                    cur = p
            if cur and len(cur) > 50:
                chunks.append({'id': f'c{cid}', 'text': cur, 'source': os.path.relpath(path, docs_dir)})
                cid += 1

    return chunks


def build_vector_kb(docs_dir: str, model_name: str = MODEL_NAME) -> Dict[str, Any]:
    model = SentenceTransformer(model_name)
    chunks = _gather_texts(docs_dir)
    if not chunks:
        raise ValueError('No textual documents found to build vector KB')

    texts = [c['text'] for c in chunks]
    embs = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    # normalize for cosine/inner product search
    faiss.normalize_L2(embs)
    dim = embs.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embs)

    faiss.write_index(index, INDEX_PATH)

    # save metadata
    with open(META_PATH, 'w', encoding='utf-8') as f:
        json.dump({'chunks': chunks, 'model': model_name}, f, ensure_ascii=False, indent=2)

    return {'n_chunks': len(chunks), 'index_path': INDEX_PATH, 'meta_path': META_PATH}


def query_vector_kb(query: str, top_k: int = 5, model_name: str = MODEL_NAME) -> List[Dict[str, Any]]:
    if not os.path.exists(INDEX_PATH) or not os.path.exists(META_PATH):
        return []
    model = SentenceTransformer(model_name)
    q_emb = model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(q_emb)
    index = faiss.read_index(INDEX_PATH)
    D, I = index.search(q_emb, top_k)
    with open(META_PATH, 'r', encoding='utf-8') as f:
        meta = json.load(f)
    results = []
    for score, idx in zip(D[0], I[0]):
        if idx < 0 or idx >= len(meta['chunks']):
            continue
        c = meta['chunks'][int(idx)]
        results.append({'id': c['id'], 'text': c['text'], 'source': c['source'], 'score': float(score)})
    return results
