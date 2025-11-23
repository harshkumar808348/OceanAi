from fastapi import APIRouter
from fastapi.responses import JSONResponse
import os
import json
from . import utils

router = APIRouter()


@router.post('/build_kb')
def build_kb():
    try:
        info = utils.build_kb_from_docs()
    except Exception as e:
        return JSONResponse(status_code=400, content={'status': 'error', 'detail': str(e)})
    return JSONResponse(status_code=200, content={'status': 'kb_built', 'details': info})


@router.get('/status')
def status():
    ready = os.path.exists(utils.KB_PATH) and os.path.exists(utils.SENTENCE_INDEX_PATH)
    docs = len([f for f in os.listdir(utils.DOCS_DIR)]) if os.path.exists(utils.DOCS_DIR) else 0
    html = len([f for f in os.listdir(utils.HTML_DIR)]) if os.path.exists(utils.HTML_DIR) else 0
    scripts = len([f for f in os.listdir(utils.SCRIPTS_DIR)]) if os.path.exists(utils.SCRIPTS_DIR) else 0
    return JSONResponse(status_code=200, content={'status': 'ok', 'kb_ready': ready, 'counts': {'docs': docs, 'html': html, 'scripts': scripts}})


@router.post('/generate_testcases')
def generate_testcases():
    try:
        tcs = utils.generate_testcases_from_html(utils.HTML_DIR)
    except Exception as e:
        return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})
    return JSONResponse(status_code=200, content={'status': 'ok', 'n_testcases': len(tcs), 'testcases': tcs})


@router.get('/list_testcases')
def list_testcases():
    if not os.path.exists(utils.TESTCASES_PATH):
        return JSONResponse(status_code=404, content={'status': 'error', 'detail': 'no_testcases'})
    with open(utils.TESTCASES_PATH, 'r', encoding='utf-8') as f:
        tcs = json.load(f)
    return JSONResponse(status_code=200, content={'status': 'ok', 'testcases': tcs})


@router.get('/query_kb')
def query_kb(q: str = None, top_n: int = 3):
    if not q:
        return JSONResponse(status_code=400, content={'status': 'error', 'detail': 'query_required'})
    try:
        results = utils.query_kb(q, top_n=top_n)
    except Exception as e:
        return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})
    return JSONResponse(status_code=200, content={'status': 'ok', 'query': q, 'results': results})
