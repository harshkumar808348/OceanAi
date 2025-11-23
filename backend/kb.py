import os
import pickle
import json
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from .config import KB_PATH, SENTENCE_INDEX_PATH, DOCS_DIR
from .io import read_text_file
import re


def build_kb_from_docs(docs_dir: str = DOCS_DIR, store_path: str = KB_PATH) -> Dict[str, Any]:
    sentences = []
    sentence_sources = []
    for root, _, files in os.walk(docs_dir):
        for fn in files:
            if not fn.lower().endswith(('.txt', '.md', '.html', '.htm')):
                continue
            path = os.path.join(root, fn)
            text = read_text_file(path)
            parts = re.split(r'(?<=[.!?])\s+', text)
            for p in parts:
                p = p.strip()
                if len(p) < 20:
                    continue
                sentences.append(p)
                sentence_sources.append({'file': os.path.relpath(path, docs_dir), 'snippet': p[:200]})

    if not sentences:
        raise ValueError('No valid sentences found in docs to build KB')

    vectorizer = TfidfVectorizer(max_features=10000, stop_words='english')
    matrix = vectorizer.fit_transform(sentences)

    with open(store_path, 'wb') as f:
        pickle.dump({'vectorizer': vectorizer, 'matrix': matrix}, f)

    with open(SENTENCE_INDEX_PATH, 'w', encoding='utf-8') as f:
        json.dump({'sentences': sentences, 'sources': sentence_sources}, f, ensure_ascii=False, indent=2)

    return {'n_sentences': len(sentences)}


def query_kb(query: str, top_n: int = 3, kb_path: str = KB_PATH) -> List[Dict[str, Any]]:
    if not os.path.exists(kb_path) or not os.path.exists(SENTENCE_INDEX_PATH):
        return []

    with open(kb_path, 'rb') as f:
        kb = pickle.load(f)

    with open(SENTENCE_INDEX_PATH, 'r', encoding='utf-8') as f:
        idx = json.load(f)

    vectorizer = kb['vectorizer']
    matrix = kb['matrix']
    qv = vectorizer.transform([query])
    sims = linear_kernel(qv, matrix).flatten()
    if sims.max() == 0:
        return []

    top_idx = sims.argsort()[::-1][:top_n]
    results = []
    for i in top_idx:
        results.append({'sentence': idx['sentences'][i], 'source': idx['sources'][i], 'score': float(sims[i])})
    return results


def reset_data():
    # Lightweight reset helper
    from .config import SCRIPTS_DIR, DOCS_DIR, HTML_DIR
    removed = {'files': []}
    for p in (KB_PATH, SENTENCE_INDEX_PATH, ):
        try:
            if os.path.exists(p):
                os.remove(p)
                removed['files'].append(p)
        except Exception:
            pass
    try:
        if os.path.exists(SCRIPTS_DIR):
            for fn in os.listdir(SCRIPTS_DIR):
                fp = os.path.join(SCRIPTS_DIR, fn)
                if os.path.isfile(fp):
                    os.remove(fp)
                    removed['files'].append(fp)
    except Exception:
        pass

    for folder in (DOCS_DIR, HTML_DIR):
        try:
            if os.path.exists(folder):
                for fn in os.listdir(folder):
                    fp = os.path.join(folder, fn)
                    if os.path.isfile(fp):
                        os.remove(fp)
                        removed['files'].append(fp)
        except Exception:
            pass

    return removed
