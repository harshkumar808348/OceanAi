# Complete QA Pipeline - Setup & Workflow Guide

## ✅ Fixed Issues

1. **GEMNAI_API_KEY not loaded** → Now loads `.env` file in backend startup
2. **0 testcases generated** → Added proper validation and error messages
3. **Better error messages** → Clear guidance on what needs to happen next

---

## Prerequisites Checklist

Before using the system, ensure:

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] All packages installed: `pip install -r requirements.txt`
- [ ] `.env` file with `GEMNAI_API_KEY` set
- [ ] Backend can start: `python -m uvicorn backend.main:app --reload`

---

## Step-by-Step Workflow

### Step 1: Start the Backend

**Terminal 1:**
```bash
cd "C:\My PC\OceanAi"
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### Step 2: Start Streamlit UI

**Terminal 2:**
```bash
cd "C:\My PC\OceanAi"
streamlit run streamlit_app.py
```

Expected output:
```
You can now view your Streamlit app in your browser.
  URL: http://localhost:8501
```

You should see:
- ✅ **Backend is running** (green message at top)

---

## Usage Workflow

### Phase 1: Ingest Documentation

1. **Prepare files:**
   - Create or gather `.txt`, `.md`, or `.html` files
   - Example: user guide, API docs, feature specifications

2. **Upload to Streamlit:**
   - Click **"Choose files"** button
   - Select multiple documentation files
   - Click **"Ingest files"** button

3. **Verify ingestion:**
   - You should see: `{'status': 'ok', 'saved': [...], 'errors': []}`
   - Files are now in `data/docs/` or `data/html/`

4. **Check status:**
   - Click **"Check KB Status"** in sidebar
   - You should see:
     ```json
     {
       "status": "ok",
       "kb_ready": false,
       "counts": {"docs": 2, "html": 1, "scripts": 0}
     }
     ```

---

### Phase 2: Build Knowledge Base

1. **Build KB from documents:**
   - Click **"Build Knowledge Base"** in sidebar

2. **Wait for completion:**
   - You should see: `{'status': 'kb_built', 'details': {'n_sentences': 150}}`

3. **Check status again:**
   - Click **"Check KB Status"** again
   - `kb_ready` should now be `true`
   - This means `data/kb.pkl` and `data/sentences.json` were created

---

### Phase 3: Generate Test Cases

1. **Generate testcases:**
   - Click **"Generate Testcases"** in sidebar

2. **What happens:**
   - Backend scans HTML files in `data/html/`
   - For each interactive element (button, input, etc.):
     - Queries the KB for related documentation
     - Maps documentation to test expectations
     - Generates a grounded testcase
   - Saves to `data/testcases.json`

3. **Expected output:**
   ```
   Generated 12 testcases
   - TC-1: Test button Login
   - TC-2: Test input Username
   - TC-3: Test input Password
   ...
   ```

4. **Error: "Generated 0 testcases"**
   - **Cause 1:** No HTML files ingested
     - **Fix:** Upload HTML files in Phase 1
   - **Cause 2:** KB not built
     - **Fix:** Run "Build Knowledge Base" in Phase 2
   - **Cause 3:** No documentation matches HTML elements
     - **Fix:** Add more relevant documentation

---

### Phase 4: Generate Selenium Scripts

#### Option A: Use Deterministic Script Generator

1. **In sidebar, enter:**
   - Testcase ID (or leave empty for all)
   - Base URL (e.g., `https://myapp.com`)

2. **Click "Generate Selenium Scripts"**

3. **Scripts saved to:**
   - `data/scripts/TC-1.py`
   - `data/scripts/TC-2.py`
   - etc.

#### Option B: Use LLM-Generated Scripts (Recommended)

1. **In main section, select a testcase:**
   - Dropdown shows list of testcases
   - Select one (e.g., "TC-1: Test button Login")

2. **Click "Generate Selenium Script (LLM)"**

3. **What happens:**
   - Backend loads the HTML file
   - Queries KB for documentation snippets
   - Sends to Gemini API with full context:
     - HTML markup
     - Documentation references
     - Element selectors
     - Expected actions
   - Gemini generates a runnable Selenium script

4. **Script shown:**
   - Displayed in browser with syntax highlighting
   - Saved to `data/scripts/LLM-TC-1-xxxxxxxx.py`

---

## Error Messages & Solutions

### ❌ "Backend not reachable at http://127.0.0.1:8000"

**Fix:**
1. Ensure backend is running in Terminal 1
2. Check no firewall blocks port 8000
3. Try different port: `--port 8001` (update Streamlit backend URL)

### ❌ "No LLM API key provided. Set GEMNAI_API_KEY or OPENAI_API_KEY in .env"

**Fix:**
1. Check `.env` file has `GEMNAI_API_KEY=...` (non-empty)
2. Restart the backend (it loads .env on startup)
3. Verify: `python test_gemini.py` shows ✅

### ❌ "No HTML files found in data/html/. Please ingest HTML files first"

**Fix:**
1. Upload HTML files using Streamlit file uploader
2. Click "Ingest files"
3. Verify files appear in `data/html/` folder

### ❌ "Knowledge Base not built yet. Please build the KB first: POST /build_kb"

**Fix:**
1. Click "Build Knowledge Base" in sidebar
2. Wait for completion message
3. Then try "Generate Testcases" again

### ❌ "Generated 0 testcases"

**Fix:**
1. Ensure HTML was ingested (see above error)
2. Ensure KB was built (see above error)
3. Ensure documentation is relevant to HTML elements
4. Add more descriptive documentation if needed

---

## File Structure

```
data/
├── docs/                    # Ingested documentation files
│   ├── api_guide.md
│   ├── user_manual.txt
│   └── features.md
├── html/                    # Ingested HTML files
│   ├── login.html
│   ├── checkout.html
│   └── dashboard.html
├── scripts/                 # Generated Selenium scripts
│   ├── TC-1.py
│   ├── TC-2.py
│   └── LLM-TC-3-xxxxxxx.py
├── kb.pkl                   # TF-IDF Knowledge Base (binary)
├── sentences.json           # KB sentences index (JSON)
└── testcases.json           # Generated testcases (JSON)
```

---

## Testing Generated Scripts

After generating a Selenium script:

```bash
# 1. Review the script
cat data/scripts/TC-1.py

# 2. Run it
python data/scripts/TC-1.py

# 3. It will:
# - Open Chrome browser
# - Navigate to BASE_URL
# - Execute the testcase steps
# - Print results
```

---

## Workflow Summary

```
┌─────────────────────────────────────────────────────────────┐
│ 1. INGEST DOCUMENTATION & HTML                             │
│    └─ Upload files → Backend stores in data/docs & data/html│
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. BUILD KNOWLEDGE BASE                                     │
│    └─ TF-IDF vectorizer processes docs → kb.pkl + index    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. GENERATE TEST CASES                                      │
│    └─ Map HTML elements → KB hits → Grounded testcases     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. GENERATE SELENIUM SCRIPTS                                │
│    ┌─ Deterministic: Fixed template + selectors            │
│    └─ LLM: Gemini generates from context → Runnable Python │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. RUN & VALIDATE                                           │
│    └─ Execute scripts against live application             │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Commands

**Check everything is running:**
```bash
# Test backend
curl http://127.0.0.1:8000/status

# Test Gemini
python test_gemini.py

# Check data directory
ls data/
```

**Reset everything:**
```bash
# Remove all generated data
rm -r data/kb.pkl data/sentences.json data/testcases.json data/scripts/*
```

---

## Support & Debugging

**Backend logs show:**
```
INFO: /ingest - Files ingested
INFO: /build_kb - KB built with N sentences
INFO: /generate_testcases - Generated N testcases
INFO: Attempting to generate script with Gemini
INFO: Gemini script generation succeeded
```

**If things aren't working:**
1. Check backend terminal for error logs
2. Check Streamlit terminal for UI errors
3. Verify `.env` file has valid keys
4. Run `python test_gemini.py` to verify Gemini works
5. Ensure all files are in `data/` folder

---

## Next Steps

✅ Backend running with .env loaded  
✅ Better error messages for debugging  
✅ Proper testcase generation with validation  

**You're ready to:**
1. Start backend
2. Start Streamlit
3. Upload documentation
4. Build KB
5. Generate testcases
6. Generate Selenium scripts
7. Run and validate!
