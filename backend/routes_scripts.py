from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from typing import List
import os
import json
from . import utils

router = APIRouter()


@router.post('/generate_script')
def generate_script(tc_id: str = None, base_url: str = None):
    # read testcase file
    if not os.path.exists(utils.TESTCASES_PATH):
        raise HTTPException(status_code=404, detail='No testcases generated yet')
    with open(utils.TESTCASES_PATH, 'r', encoding='utf-8') as f:
        tcs = json.load(f)

    selected = []
    if tc_id is None:
        selected = tcs
    else:
        selected = [t for t in tcs if t['id'] == tc_id]
    if not selected:
        raise HTTPException(status_code=404, detail='Test case not found')

    paths = []
    for tc in selected:
        try:
            p = utils.generate_selenium_script(tc, base_url=base_url)
            paths.append(os.path.abspath(p))
        except Exception as e:
            return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})

    return JSONResponse(status_code=200, content={'status': 'ok', 'generated': paths})


@router.get('/download_script')
def download_script(filename: str = None):
    if not filename:
        return JSONResponse(status_code=400, content={'status': 'error', 'detail': 'filename required'})
    candidate = filename
    if not os.path.isabs(candidate):
        candidate = os.path.join(utils.SCRIPTS_DIR, candidate)
    if not os.path.exists(candidate):
        return JSONResponse(status_code=404, content={'status': 'error', 'detail': 'file_not_found', 'path': candidate})
    return FileResponse(candidate, media_type='text/x-python', filename=os.path.basename(candidate))


@router.post('/generate_script_llm')
def generate_script_llm(tc_id: str):
    # load testcases
    if not os.path.exists(utils.TESTCASES_PATH):
        return JSONResponse(status_code=404, content={'status': 'error', 'detail': 'no_testcases'})
    with open(utils.TESTCASES_PATH, 'r', encoding='utf-8') as f:
        tcs = json.load(f)
    selected = [t for t in tcs if t['id'] == tc_id]
    if not selected:
        return JSONResponse(status_code=404, content={'status': 'error', 'detail': 'tc_not_found'})
    tc = selected[0]

    try:
        from .llm_client import generate_script_for_testcase
        out, path = generate_script_for_testcase(tc)
    except Exception as e:
        return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})

    return JSONResponse(status_code=200, content={'status': 'ok', 'script': out, 'path': path})
