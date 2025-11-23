from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse
from typing import List
import os
from . import utils

router = APIRouter()


@router.post('/ingest')
async def ingest(files: List[UploadFile] = File(...)):
    """Ingest provided documents and HTML files into the data folder.

    Validates file types and sizes. Returns structured JSON.
    """
    MAX_SIZE = 5 * 1024 * 1024  # 5 MB per file
    ALLOWED_EXT = ('.txt', '.md', '.html', '.htm')
    saved = []
    errors = []

    for f in files:
        filename = f.filename
        lower = filename.lower()
        ext_ok = any(lower.endswith(ext) for ext in ALLOWED_EXT)
        if not ext_ok:
            errors.append({'file': filename, 'error': 'unsupported_file_type'})
            continue

        content = await f.read()
        if not content:
            errors.append({'file': filename, 'error': 'empty_file'})
            continue
        if len(content) > MAX_SIZE:
            errors.append({'file': filename, 'error': 'file_too_large'})
            continue

        if lower.endswith(('.html', '.htm')):
            dest = os.path.join(utils.HTML_DIR, filename)
        else:
            dest = os.path.join(utils.DOCS_DIR, filename)

        try:
            with open(dest, 'wb') as out:
                out.write(content)
            saved.append(os.path.relpath(dest))
        except Exception as e:
            errors.append({'file': filename, 'error': 'save_failed', 'detail': str(e)})

    resp = {'status': 'ok' if saved else 'error', 'saved': saved, 'errors': errors}
    return JSONResponse(status_code=200 if saved else 400, content=resp)


@router.post('/reset')
def reset():
    try:
        removed = utils.reset_data()
    except Exception as e:
        return JSONResponse(status_code=500, content={'status': 'error', 'detail': str(e)})
    return JSONResponse(status_code=200, content={'status': 'ok', 'removed': removed})
