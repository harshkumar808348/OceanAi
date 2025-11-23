#  QA Automation Platform

## Overview

It is  autonomous QA pipeline that ingests documentation and HTML, builds a grounded knowledge base, generates documentation-grounded testcases, and emits runnable Selenium Python scripts. It features a FastAPI backend, a Streamlit UI, and supports both deterministic (TF-IDF) and LLM-based (Gemini, OpenAI) script generation.

---

## Features

- **Document & HTML Ingestion**: Upload `.txt`, `.md`, `.html` files via UI
- **Grounded Knowledge Base**: TF-IDF vectorizer for deterministic retrieval
- **Vector KB (optional)**: Sentence-transformers + FAISS for semantic search
- **Testcase Generation**: Extracts grounded test steps from docs + HTML
- **Selenium Script Generation**: Deterministic or LLM-backed (Gemini/OpenAI)
- **No Hallucinations**: All steps are grounded in documentation
- **Streamlit UI**: Easy-to-use frontend for the entire workflow
- **Modular Backend**: FastAPI with clear, maintainable modules

---

## Quick Start

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd OceanAi
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv .venv
# On Windows:
.\.venv\Scripts\Activate.ps1
# On Mac/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root:
```dotenv
GEMNAI_API_KEY=your_gemini_api_key_here
GEMNAI_MODEL=gemini-2.5-flash
# Optionally, for OpenAI fallback:
# OPENAI_API_KEY=sk-your-openai-key
# OPENAI_MODEL=gpt-4
```

### 5. Start the Backend
```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### 6. Start the Streamlit UI
```bash
streamlit run streamlit_app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Usage Workflow

1. **Upload Documentation & HTML**: Use the UI to upload `.txt`, `.md`, `.html` files.
2. **Build Knowledge Base**: Click "Build Knowledge Base" in the sidebar.
3. **Generate Testcases**: Click "Generate Testcases". Testcases are grounded in your docs.
4. **Generate Selenium Scripts**:
   - Deterministic: Use sidebar to generate scripts for all/selected testcases.
   - LLM-backed: Select a testcase and click "Generate Selenium Script (LLM)" for Gemini/OpenAI output.
5. **Run Scripts**: Scripts are saved in `data/scripts/` and can be run directly with Python.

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
│   ├── llm_client.py        # LLM orchestration (Gemini/OpenAI)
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
├── requirements.txt         # Python dependencies
├── .env                     # API keys and config
├── test_gemini.py           # Gemini API test script
├── README.md                # This file
├── STARTUP_GUIDE.md         # Step-by-step startup guide
├── WORKFLOW_GUIDE.md        # Complete workflow guide
├── GEMINI_SETUP.md          # Gemini API setup
├── FIXES_SUMMARY.md         # Technical summary of fixes
└── QUICK_START.md           # Quick reference
```

---

## Dependencies

- Python 3.8+
- fastapi
- uvicorn
- streamlit
- requests
- beautifulsoup4
- scikit-learn
- sentence-transformers
- faiss-cpu
- selenium
- webdriver-manager
- python-dotenv
- openai
- google-generative-ai

Install all with:
```bash
pip install -r requirements.txt
```

---

## Troubleshooting

- **Backend not reachable**: Ensure backend is running (`python -m uvicorn backend.main:app --reload`)
- **No LLM API key provided**: Check `.env` for `GEMNAI_API_KEY` and restart backend
- **Generated 0 testcases**: Make sure you uploaded HTML and built the KB
- **LLM script generation times out**: Check your internet connection, Gemini API quota, and backend logs
- **Gemini not working**: Run `python test_gemini.py` to verify API key and connectivity

---

## Additional Documentation

- See `STARTUP_GUIDE.md` for detailed setup
- See `WORKFLOW_GUIDE.md` for end-to-end workflow
- See `GEMINI_SETUP.md` for Gemini API integration
- See `FIXES_SUMMARY.md` for technical details of recent fixes
- See `QUICK_START.md` for a concise checklist

---

## License

MIT License. See `LICENSE` file for details.
