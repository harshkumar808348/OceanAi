import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

DOCS_DIR = os.path.join(DATA_DIR, 'docs')
HTML_DIR = os.path.join(DATA_DIR, 'html')
SCRIPTS_DIR = os.path.join(DATA_DIR, 'scripts')

KB_PATH = os.path.join(DATA_DIR, 'kb.pkl')
SENTENCE_INDEX_PATH = os.path.join(DATA_DIR, 'sentences.json')
TESTCASES_PATH = os.path.join(DATA_DIR, 'testcases.json')

os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(HTML_DIR, exist_ok=True)
os.makedirs(SCRIPTS_DIR, exist_ok=True)
