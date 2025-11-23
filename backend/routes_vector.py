from fastapi import APIRouter
from fastapi.responses import JSONResponse
import logging
from . import utils

router = APIRouter()


@router.post('/build_vector_kb')
def build_vector_kb():
    try:
        from . import vector_kb
        info = vector_kb.build_vector_kb(utils.DOCS_DIR)
    except Exception as e:
        logging.exception('build_vector_kb failed')
        return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})
    return JSONResponse(status_code=200, content={'status': 'ok', 'details': info})


@router.get('/query_vector_kb')
def query_vector(q: str = None, top_k: int = 5):
    if not q:
        return JSONResponse(status_code=400, content={'status': 'error', 'detail': 'query_required'})
    try:
        res = vector_kb.query_vector_kb(q, top_k=top_k)
    except Exception as e:
        logging.exception('query_vector_kb failed')
        return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})
    return JSONResponse(status_code=200, content={'status': 'ok', 'query': q, 'results': res})
