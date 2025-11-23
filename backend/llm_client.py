import os
import json
import logging
import uuid
from typing import Tuple
from . import utils, vector_kb

try:
    import openai
except Exception:
    openai = None
try:
    import google.genai as genai
except Exception:
    try:
        import google.generativeai as genai
    except Exception:
        genai = None


def _configure_keys():
    """Deprecated: No longer used. Kept for compatibility only."""
    pass


def generate_script_for_testcase(tc: dict, base_url: str = None) -> Tuple[str, str]:
    """Generate script using LLM (Gemini preferred, OpenAI fallback).

    Returns tuple (script_text, file_path)
    """
    gem_key = os.environ.get('GEMNAI_API_KEY')
    openai_key = os.environ.get('OPENAI_API_KEY')

    # Prepare HTML and snippets
    html_text = ''
    html_path = None
    preferred = os.path.join(utils.HTML_DIR, 'checkout.html')
    if os.path.exists(preferred):
        html_path = preferred
    else:
        sf = tc.get('source_file')
        if sf:
            candidate = os.path.join(utils.HTML_DIR, sf)
            if os.path.exists(candidate):
                html_path = candidate

    if html_path:
        with open(html_path, 'r', encoding='utf-8', errors='ignore') as f:
            html_text = f.read()

    q = ' '.join([tc.get('title', ''), tc.get('element', {}).get('text', '') or ''])
    snippets = []
    try:
        snippets = vector_kb.query_vector_kb(q, top_k=6)
    except Exception:
        snippets = []

    system = ("""
You are a senior Selenium (Python) engineer and test automation expert. Follow these RULES strictly when producing output:

(...rules omitted in client for brevity; route supplies full system prompt)
""")

    user_prompt = f"""
Testcase: {tc['id']} - {tc.get('title')}
Steps: {tc.get('steps')}

HTML (truncated):\n{html_text[:20000]}

Supporting document snippets:
{chr(10).join([f"- ({s.get('source')}) {s.get('text')[:800]}" for s in snippets])}

Produce a fully runnable Python script. Use precise selectors from the HTML. Return only the script in your answer (no extra explanation).
"""

    out = None
    
    # Try Gemini first if key is provided
    if gem_key:
        if genai is None:
            raise RuntimeError('Google Gemini SDK not installed. Install with: pip install google-generative-ai')
        try:
            logging.info(f'Attempting to generate script with Gemini (key={gem_key[:10]}...)')
            
            # Use google.generativeai standard API
            import google.generativeai as genai_api
            genai_api.configure(api_key=gem_key)
            model_name = os.environ.get('GEMNAI_MODEL') or 'gemini-2.5-flash'
            
            model = genai_api.GenerativeModel(model_name)
            resp = model.generate_content(user_prompt)
            
            if hasattr(resp, 'text'):
                out = resp.text
            else:
                out = str(resp)
                
            logging.info('Gemini script generation succeeded')
        except Exception as e:
            logging.warning(f'Gemini generation failed: {e}')
            # Fall through to OpenAI if available
            if not openai_key:
                raise RuntimeError(f'Gemini failed: {e}. No OPENAI_API_KEY provided as fallback.')
    
    # Fall back to OpenAI if Gemini didn't work or no key
    if not out and openai_key:
        if openai is None:
            raise RuntimeError('openai package not installed. Install with: pip install openai')
        try:
            logging.info('Attempting to generate script with OpenAI')
            openai.api_key = openai_key
            resp = openai.ChatCompletion.create(
                model=os.environ.get('OPENAI_MODEL', 'gpt-4'),
                messages=[{'role': 'system', 'content': system}, {'role': 'user', 'content': user_prompt}],
                temperature=0.0,
                max_tokens=2000,
            )
            out = resp['choices'][0]['message']['content']
            logging.info('OpenAI script generation succeeded')
        except Exception as e:
            raise RuntimeError(f'OpenAI failed: {e}')
    
    # If still no output, error
    if not out:
        raise RuntimeError('No LLM API key provided. Set GEMNAI_API_KEY or OPENAI_API_KEY in .env')

    # store script file
    fn = f"LLM-{tc['id']}-{uuid.uuid4().hex[:8]}.py"
    path = os.path.join(utils.SCRIPTS_DIR, fn)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)

    return out, path
