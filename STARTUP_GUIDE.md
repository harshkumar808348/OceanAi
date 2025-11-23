# Testing Brain — Startup Guide

## Problem Fixed

The **"Backend not reachable" error** and **"Testcase list is empty"** issues have been resolved by:

1. **Exporting config paths from `backend/utils.py`** — Routes now properly access `DOCS_DIR`, `KB_PATH`, `TESTCASES_PATH`, etc.
2. **Adding startup health check in Streamlit** — UI now checks backend availability on load and shows a retry button if unreachable.
3. **Lazy imports for heavy dependencies** — Backend can start without optional packages (sentence-transformers, faiss, openai) preventing import failures.
4. **Better error messaging** — Clear guidance when backend is down, including exact commands to run.

---

## Prerequisites

Before starting, install required Python packages in your virtual environment:

### Option A: Using requirements.txt (if available)
```bash
pip install -r requirements.txt
```

### Option B: Install packages individually
```bash
pip install fastapi uvicorn streamlit requests beautifulsoup4 scikit-learn python-dotenv
pip install sentence-transformers faiss-cpu pymupdf selenium webdriver-manager openai google-generative-ai
```

---

## Startup Instructions

### Step 1: Activate Virtual Environment

**PowerShell:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force
.\venv\Scripts\Activate.ps1
```

Or if using `.venv`:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force
.\.venv\Scripts\Activate.ps1
```

### Step 2: Start the FastAPI Backend Server

In a **terminal/PowerShell**, navigate to the project root and run:
```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

**What to expect:**
- You should see: `Uvicorn running on http://127.0.0.1:8000`
- The backend is now serving at `http://127.0.0.1:8000`
- OpenAPI docs available at `http://127.0.0.1:8000/docs`

### Step 3: Start Streamlit UI (in a different terminal)

In a **new terminal/PowerShell**, navigate to the project root and run:
```bash
streamlit run streamlit_app.py
```

**What to expect:**
- Streamlit will open in your browser (usually `http://localhost:8501`)
- You should see the **"✅ Backend is running"** message at the top
- The Testcase selection dropdown will be populated if testcases exist

---

## Troubleshooting

### Issue: "⚠️ Backend not reachable"

**Solution:**
1. Ensure the backend server is running (see Step 2 above)
2. Verify it's on `http://127.0.0.1:8000`
3. Test directly: `curl http://127.0.0.1:8000/status` or visit `http://127.0.0.1:8000/docs` in your browser
4. In the Streamlit UI, click **"🔄 Retry connection"** button

### Issue: "Testcase list is empty"

**Solution:**
1. Backend must be running (see "Backend not reachable" above)
2. Ingest documentation and HTML files:
   - Use the **Upload** section to add files (`.txt`, `.md`, `.html`)
   - Click **"Ingest files"**
3. Build the Knowledge Base:
   - Click **"Build Knowledge Base"** in the sidebar
4. Generate Testcases:
   - Click **"Generate Testcases"** in the sidebar
5. Once generated, the **Testcase selector** will populate automatically

### Issue: Missing Python packages

**Error:** `ModuleNotFoundError: No module named 'xxx'`

**Solution:**
```bash
pip install beautifulsoup4 scikit-learn sentence-transformers faiss-cpu pymupdf selenium webdriver-manager openai google-generative-ai
```

### Issue: Port 8000 already in use

**Error:** `OSError: [Errno 48] Address already in use`

**Solution:** Change the port:
```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001
```
Then update the Streamlit UI backend URL in the sidebar to `http://127.0.0.1:8001`

---

## Testing the System

### 1. Upload Sample Documentation
- Create or use existing `.txt`, `.md`, or `.html` files
- Upload them via the Streamlit UI
- Verify they appear in `data/docs/` or `data/html/` folders

### 2. Build Knowledge Base
- Click **"Build Knowledge Base"**
- Check `data/kb.pkl` and `data/sentences.json` are created

### 3. Generate Testcases
- Click **"Generate Testcases"**
- Verify `data/testcases.json` is created
- Testcases should appear in the selector dropdown

### 4. Generate Selenium Scripts
- Select a testcase and click **"Generate Selenium Script (LLM)"**
- Or use **"Generate Selenium Scripts"** to generate for multiple testcases
- Scripts will be saved to `data/scripts/`

---

## File Structure

```
OceanAi/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration paths
│   ├── utils.py             # Compatibility shim (exports configs)
│   ├── html_parser.py       # HTML parsing utilities
│   ├── kb.py                # Knowledge base (TF-IDF)
│   ├── vector_kb.py         # Vector KB (sentence-transformers + FAISS)
│   ├── testcase_generator.py # Generate test cases from HTML + KB hits
│   ├── script_generator.py  # Generate Selenium scripts
│   ├── selenium_template.py # Selenium script template
│   ├── llm_client.py        # LLM orchestration (Gemini/Gemnai + OpenAI)
│   ├── routes_ingest.py     # Ingest endpoints
│   ├── routes_kb.py         # KB endpoints
│   ├── routes_vector.py     # Vector KB endpoints
│   └── routes_scripts.py    # Script generation endpoints
├── data/
│   ├── docs/                # Ingested documentation
│   ├── html/                # Ingested HTML files
│   ├── scripts/             # Generated Selenium scripts
│   ├── kb.pkl               # TF-IDF KB pickle
│   ├── sentences.json       # KB sentences index
│   └── testcases.json       # Generated test cases
├── streamlit_app.py         # Streamlit UI
├── requirements.txt         # Python dependencies (optional)
└── STARTUP_GUIDE.md         # This file
```

---

## Key Features

✅ **Deterministic Knowledge Base** — TF-IDF vectorizer for grounded testcase generation  
✅ **Vector KB Option** — Sentence-transformers + FAISS for semantic search  
✅ **HTML Parsing** — Intelligent CSS/id/name selector extraction  
✅ **LLM Integration** — Google Gemini/Gemnai + OpenAI fallback  
✅ **Selenium Script Generation** — Runnable Python scripts with defensive waits  
✅ **Grounded Output** — All testcase steps tied to documentation snippets  

---

## Environment Variables (Optional)

Create a `.env` file in the project root for LLM API keys:

```bash
# Google Gemini/Gemnai
GEMNAI_API_KEY=your_gemnai_key_here

# Or OpenAI
OPENAI_API_KEY=your_openai_key_here
```

---

## Support

If you encounter issues:
1. Check the terminal output for error messages
2. Verify backend is running: `curl http://127.0.0.1:8000/status`
3. Check Streamlit logs in the terminal
4. Ensure all required packages are installed
5. Review the file structure matches the layout above
