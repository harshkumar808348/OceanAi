# Quick Start Checklist

## ✅ All Issues Fixed

- [x] GEMNAI_API_KEY not loaded → Fixed (backend now loads .env)
- [x] Generated 0 testcases error unclear → Fixed (proper validation + error messages)
- [x] Gemini integration broken → Fixed (priority Gemini, fallback OpenAI)
- [x] Backend connectivity issues → Fixed (health checks, retry button)

---

## Pre-Flight Checks (Run These First)

```bash
# 1. Check .env file exists and has API key
cat .env | grep GEMNAI_API_KEY
# Expected: GEMNAI_API_KEY=AIzaSyAR...

# 2. Test Gemini API
python test_gemini.py
# Expected: ✅ All checks passed! Gemini is ready to use.

# 3. Check Python environment
python --version
# Expected: Python 3.8+

# 4. Check required packages
pip list | grep -E "fastapi|uvicorn|streamlit|google-generativeai"
# Expected: All packages listed
```

---

## 🚀 Start the System (3 Steps)

### Step 1: Start Backend (Terminal 1)
```bash
cd "C:\My PC\OceanAi"
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

**Wait for:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### Step 2: Start Streamlit (Terminal 2)
```bash
cd "C:\My PC\OceanAi"
streamlit run streamlit_app.py
```

**Wait for:**
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

Browser should open automatically. If not, go to `http://localhost:8501`

### Step 3: Verify Connection
In the Streamlit UI, you should see at the top:
```
✅ Backend is running
```

If you see red error, click the "🔄 Retry connection" button.

---

## 📝 Usage Workflow

### 1. Upload Documentation
- Click **"Choose files"** button
- Select `.txt`, `.md`, or `.html` files (documentation)
- Click **"Ingest files"** button
- See green success message

### 2. Build Knowledge Base
- Click **"Build Knowledge Base"** in sidebar
- Wait for message: `{'status': 'kb_built', ...}`

### 3. Generate Testcases
- Click **"Generate Testcases"** in sidebar
- You should see: `Generated X testcases` (where X > 0)
- If error, check:
  - [ ] Did you upload documentation? (Phase 1)
  - [ ] Did you build KB? (Phase 2)
  - [ ] Does documentation relate to HTML?

### 4. Generate Selenium Scripts
**Option A: Simple (Deterministic)**
- In sidebar, enter testcase ID and base URL
- Click **"Generate Selenium Scripts"**
- Scripts saved to `data/scripts/`

**Option B: Advanced (LLM-Generated with Gemini)**
- Select testcase from dropdown
- Click **"Generate Selenium Script (LLM)"**
- Gemini generates a context-aware script
- Script appears with syntax highlighting
- Saved to `data/scripts/LLM-TC-X-XXXXX.py`

### 5. Run Scripts
```bash
# Run a generated script
python data/scripts/TC-1.py

# Or run an LLM-generated script
python data/scripts/LLM-TC-1-xxxxxxxx.py
```

---

## 🔧 Troubleshooting

### Problem: "Backend not reachable"
**Solution:**
- Ensure Terminal 1 is running (backend started)
- Check http://127.0.0.1:8000/docs is accessible
- Try different port: `--port 8001`
- Click "🔄 Retry connection" button

### Problem: "Generated 0 testcases"
**Solution:**
1. Check you ingested HTML files (not just text docs)
2. Check KB was built (click "Check KB Status")
3. Ensure documentation mentions HTML elements
4. See detailed error in backend terminal

### Problem: "No LLM API key provided"
**Solution:**
- Restart backend (it loads .env on startup)
- Check `.env` file has `GEMNAI_API_KEY=...` (not empty)
- Run `python test_gemini.py`
- Restart Streamlit after fixing .env

### Problem: Script generation fails
**Solution:**
- Check backend logs for error
- Run `python test_gemini.py` to verify Gemini works
- Ensure internet connection (Gemini is cloud-based)
- Check Google Cloud API quota

---

## 📊 File Structure After Usage

```
C:\My PC\OceanAi\
├── data/
│   ├── docs/                    # Your documentation
│   │   ├── api_guide.txt
│   │   ├── user_manual.md
│   │   └── features.txt
│   ├── html/                    # Your HTML files
│   │   ├── login.html
│   │   ├── checkout.html
│   │   └── dashboard.html
│   ├── scripts/                 # Generated Selenium scripts
│   │   ├── TC-1.py
│   │   ├── TC-2.py
│   │   ├── LLM-TC-3-abc12345.py
│   │   └── LLM-TC-4-def67890.py
│   ├── kb.pkl                   # Knowledge base (binary)
│   ├── sentences.json           # KB index (text)
│   └── testcases.json           # Testcases (JSON)
├── backend/                     # Backend code
├── streamlit_app.py             # Streamlit UI
├── test_gemini.py               # Gemini test script
├── .env                         # Environment variables (GEMNAI_API_KEY)
├── STARTUP_GUIDE.md             # Detailed startup guide
├── WORKFLOW_GUIDE.md            # Complete workflow guide
├── GEMINI_SETUP.md              # Gemini integration docs
└── FIXES_SUMMARY.md             # This document
```

---

## 🔐 Security Note

**NEVER commit `.env` to git!**

`.env` contains:
- `GEMNAI_API_KEY` - Your Google API key
- Other sensitive configuration

**To prevent accidents:**
```bash
# Make sure .gitignore includes .env
echo ".env" >> .gitignore
```

---

## 📞 Quick Reference

| Action | Command |
|--------|---------|
| Start backend | `python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000` |
| Start Streamlit | `streamlit run streamlit_app.py` |
| Test Gemini | `python test_gemini.py` |
| Check backend health | `curl http://127.0.0.1:8000/status` |
| View API docs | `http://127.0.0.1:8000/docs` |
| View Streamlit | `http://localhost:8501` |
| Reset all data | `rm -r data/kb.pkl data/sentences.json data/testcases.json` |

---

## ✨ Key Features

✅ **Grounded Knowledge Base** — Uses your documentation to generate testcases  
✅ **Intelligent HTML Parsing** — Finds clickable elements and form fields  
✅ **Gemini Integration** — LLM generates Selenium scripts with full context  
✅ **Streamlit UI** — Easy-to-use interface for the entire workflow  
✅ **Runnable Scripts** — Generated Python scripts ready to execute  
✅ **No Hallucinations** — Every step grounded in your documentation  

---

## 🎉 You're Ready!

All systems go. Start the backend and Streamlit, then:

1. Upload documentation
2. Build KB
3. Generate testcases
4. Generate scripts
5. Run tests!

Questions? Check the detailed guides:
- `STARTUP_GUIDE.md` - Basic setup
- `WORKFLOW_GUIDE.md` - Complete workflow
- `GEMINI_SETUP.md` - Gemini configuration
- `FIXES_SUMMARY.md` - Technical details of fixes

Happy testing! 🚀
