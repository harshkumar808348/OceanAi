import streamlit as st
import requests
from requests.exceptions import RequestException
import os
from pathlib import Path
import time

session = requests.Session()
session.trust_env = False
BACKEND = st.sidebar.text_input('Backend base URL', value='https://oceanai-0kd6.onrender.com')

# Initialize session state for tracking backend health
if 'backend_checked' not in st.session_state:
    st.session_state.backend_checked = False
    st.session_state.backend_healthy = False
    st.session_state.last_check_time = 0


def _safe_get(path: str, timeout: int = 8):
    try:
        return session.get(path, timeout=timeout)
    except RequestException as e:
        st.error(f'Could not reach backend at {path}: {e}')
        return None


def _safe_post(path: str, files=None, params=None, json=None, timeout: int = 30):
    try:
        return session.post(path, files=files, params=params, json=json, timeout=timeout)
    except RequestException as e:
        st.error(f'Could not reach backend at {path}: {e}')
        return None


def backend_available(force_check: bool = False) -> bool:
    """Return True if the backend responds to /status.
    
    Uses caching to avoid excessive checks (cache valid for 2 seconds).
    """
    now = time.time()
    if not force_check and st.session_state.backend_checked:
        if (now - st.session_state.last_check_time) < 2:
            return st.session_state.backend_healthy
    
    try:
        r = session.get(f"{BACKEND}/status", timeout=3)
        result = r is not None and r.status_code == 200
    except RequestException:
        result = False
    
    st.session_state.backend_checked = True
    st.session_state.backend_healthy = result
    st.session_state.last_check_time = now
    return result

st.title('Testing Brain — Ingest & Generate')

# Show backend status prominently at the top
if not backend_available(force_check=True):
    st.error(
        f'⚠️ **Backend not reachable** at `{BACKEND}`. '  
        'Please ensure the FastAPI server is running. '
        'Run in a terminal: `python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000`'
    )
    if st.button('🔄 Retry connection', key='retry_backend'):
        st.session_state.backend_checked = False
        st.rerun()
else:
    st.success('✅ Backend is running')

st.sidebar.header('Actions')

uploaded = st.file_uploader('Upload documentation or HTML files', accept_multiple_files=True)
if uploaded:
    if st.button('Ingest files'):
        if not backend_available():
            st.error(f'Backend not reachable at {BACKEND}. Start the FastAPI server (uvicorn) and try again.')
        else:
            files = [('files', (f.name, f.getvalue(), f.type or 'application/octet-stream')) for f in uploaded]
            resp = _safe_post(f'{BACKEND}/ingest', files=files)
            if resp is not None:
                try:
                    st.write(resp.json())
                except Exception:
                    st.write(resp.text)

if st.sidebar.button('Build Knowledge Base'):
    if not backend_available():
        st.error(f'Backend not reachable at {BACKEND}. Start the FastAPI server (uvicorn) and try again.')
    else:
        st.info('Building KB...')
        resp = _safe_post(f'{BACKEND}/build_kb')
        if resp is not None:
            try:
                st.write(resp.json())
            except Exception:
                st.write(resp.text)

if st.sidebar.button('Check KB Status'):
    resp = _safe_get(f'{BACKEND}/status')
    if resp is not None:
        try:
            st.write(resp.json())
        except Exception:
            st.write(resp.text)

if st.sidebar.button('Generate Testcases'):
    if not backend_available():
        st.error(f'Backend not reachable at {BACKEND}. Start the FastAPI server (uvicorn) and try again.')
    else:
        st.info('Generating testcases from HTML and docs...')
        resp = _safe_post(f'{BACKEND}/generate_testcases')
        if resp is not None:
            try:
                data = resp.json()
            except Exception:
                st.error('Unexpected response from backend')
                data = {}
            st.success(f"Generated {data.get('n_testcases',0)} testcases")
            if data.get('testcases'):
                for tc in data['testcases']:
                    with st.expander(f"{tc['id']}: {tc['title']}"):
                        st.write('Source file:', tc.get('source_file'))
                        st.write('Element:', tc.get('element'))
                        st.write('Steps:', tc.get('steps'))
                        st.write('Grounding excerpts:')
                        for g in tc.get('grounding', []):
                            st.write('-', g.get('sentence'))


st.markdown('---')
st.header('Generate LLM-backed Selenium Script')

# Fetch existing testcases with clear messaging
if not backend_available():
    st.warning(
        '⚠️ **Backend not reachable** — Testcase list is empty until the backend starts. '
        f'Make sure the server is running on `{BACKEND}`'
    )
    tcs = []
else:
    resp = _safe_get(f'{BACKEND}/list_testcases')
    if resp is not None:
        if resp.status_code == 200:
            try:
                data = resp.json()
                tcs = data.get('testcases', [])
                if not tcs:
                    st.info('📋 No testcases generated yet. Generate some with the **Generate Testcases** button.', icon='ℹ️')
            except Exception as e:
                st.error(f'Failed to parse testcase list: {e}')
                tcs = []
        elif resp.status_code == 404:
            st.info('📋 No testcases generated yet. Generate some with the **Generate Testcases** button.', icon='ℹ️')
            tcs = []
        else:
            st.error(f'Failed to fetch testcases: HTTP {resp.status_code}')
            tcs = []
    else:
        tcs = []

if tcs:
    tc_map = {tc['id']: tc for tc in tcs}
    tc_ids = [''] + list(tc_map.keys())
    sel = st.selectbox('Select Testcase', tc_ids)
else:
    sel = None
    tc_map = {}
if sel and tc_map:
    tc = tc_map.get(sel)
    if tc:
        st.write('Title:', tc.get('title'))
        st.write('Steps:', tc.get('steps'))
        st.write('Grounding:')
        for g in tc.get('grounding', []):
            st.write('-', g.get('sentence'))
        if st.button('Generate Selenium Script (LLM)'):
            if not backend_available():
                st.error(f'Backend not reachable at {BACKEND}. Start the backend and try again.')
            else:
                st.info('Requesting LLM-generated script...')
                r = _safe_post(f'{BACKEND}/generate_script_llm', params={'tc_id': sel})
                if r is not None and r.status_code == 200:
                    try:
                        script = r.json().get('script', '')
                    except Exception:
                        script = r.text
                    st.code(script, language='python')
                    st.success('Script generated and saved to server')
                elif r is not None:
                    try:
                        st.error(r.json())
                    except Exception:
                        st.error(r.text)

st.sidebar.header('Scripts')
tc_to_run = st.sidebar.text_input('Testcase ID (leave empty for all)')
base_url = st.sidebar.text_input('Base URL (optional)')
if st.sidebar.button('Generate Selenium Scripts'):
    if not backend_available():
        st.error(f'Backend not reachable at {BACKEND}. Start the backend and try again.')
    else:
        st.info('Generating scripts...')
        resp = _safe_post(f'{BACKEND}/generate_script', params={'tc_id': tc_to_run or None, 'base_url': base_url or None})
        if resp is not None:
            try:
                st.write(resp.json())
                generated = resp.json().get('generated', [])
            except Exception:
                st.write(resp.text)
                generated = []
            for p in generated:
                st.success(f'Generated script: {p}')

st.markdown('---')
st.caption('This Streamlit UI talks to the FastAPI backend to ingest documents, build a grounded knowledge base, produce documentation-grounded testcases, and generate runnable Selenium Python scripts.')
