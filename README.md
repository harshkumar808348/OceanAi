# 🌊 OceanAI - Intelligent QA Automation Platform

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-00a393.svg)
![Selenium](https://img.shields.io/badge/Selenium-Automated-43B02A.svg)

**Transform documentation into executable test automation with zero hallucinations**

[Features](#-features) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Architecture](#-architecture)

</div>

---

## 🎯 What is OceanAI?

OceanAI is an autonomous QA pipeline that revolutionizes test automation by generating grounded, documentation-based test cases and runnable Selenium scripts. Unlike traditional approaches, every test step is anchored in your actual documentation—eliminating AI hallucinations and ensuring reliable, maintainable tests.

### Why OceanAI?

- ✅ **Zero Hallucinations** - All test steps are grounded in your documentation
- 🚀 **Autonomous Testing** - From docs to runnable scripts in minutes
- 🎨 **Dual Generation Modes** - Deterministic (TF-IDF) and LLM-powered (Gemini/OpenAI)
- 📊 **Smart Knowledge Base** - Vector embeddings with semantic search
- 🎭 **Beautiful UI** - Streamlit interface for seamless workflow
- 🔧 **Production Ready** - FastAPI backend with modular architecture

---

## ✨ Features

### Core Capabilities

| Feature | Description |
|---------|-------------|
| 📄 **Multi-Format Ingestion** | Upload `.txt`, `.md`, `.html` files through intuitive UI |
| 🧠 **Grounded Knowledge Base** | TF-IDF vectorizer for deterministic, reliable retrieval |
| 🔍 **Semantic Search** | Optional sentence-transformers + FAISS integration |
| 🧪 **Smart Test Generation** | Extract grounded test steps from docs + HTML structure |
| 🤖 **Dual Script Generation** | Choose deterministic or LLM-backed (Gemini/OpenAI) approaches |
| 🎯 **Context-Aware** | Every test step linked to source documentation |

### Technology Stack

```
Frontend:  Streamlit
Backend:   FastAPI + Uvicorn
ML/AI:     Gemini, OpenAI, Sentence-Transformers
Automation: Selenium WebDriver
Storage:   FAISS, Scikit-learn
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Git
- Virtual environment (recommended)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/OceanAI.git
cd OceanAI

# 2. Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\Activate.ps1

# Activate (Mac/Linux)
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root:

```env
# Required: Gemini API Key
GEMNAI_API_KEY=your_gemini_api_key_here
GEMNAI_MODEL=gemini-2.5-flash

# Optional: OpenAI Fallback
OPENAI_API_KEY=sk-your-openai-key
OPENAI_MODEL=gpt-4
```

> 💡 **Tip**: Get your free Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

### Launch

```bash
# Terminal 1: Start Backend
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2: Start UI
streamlit run streamlit_app.py
```

🎉 Open [http://localhost:8501](http://localhost:8501) and start automating!

---

## 🎬 Usage Workflow

```mermaid
graph LR
    A[Upload Docs] --> B[Build KB]
    B --> C[Generate Tests]
    C --> D[Generate Scripts]
    D --> E[Run Automation]
```

### Step-by-Step

1. **📤 Upload Documentation** - Drag and drop your docs and HTML files
2. **🏗️ Build Knowledge Base** - Click "Build Knowledge Base" to index content
3. **🧪 Generate Test Cases** - Auto-generate grounded test scenarios
4. **⚙️ Create Selenium Scripts** - Choose deterministic or LLM mode
5. **▶️ Execute Tests** - Run scripts directly from `data/scripts/`

---

## 📁 Project Structure

```
OceanAI/
├── 🎨 streamlit_app.py          # Interactive UI
├── ⚙️ backend/
│   ├── main.py                  # FastAPI application
│   ├── config.py                # Configuration management
│   ├── html_parser.py           # HTML analysis
│   ├── kb.py                    # TF-IDF knowledge base
│   ├── vector_kb.py             # Semantic search engine
│   ├── testcase_generator.py   # Test case creation
│   ├── script_generator.py     # Selenium script builder
│   ├── llm_client.py           # AI model orchestration
│   └── routes_*.py             # API endpoints
├── 💾 data/
│   ├── docs/                   # Documentation files
│   ├── html/                   # HTML sources
│   ├── scripts/                # Generated Selenium tests
│   ├── kb.pkl                  # Knowledge base index
│   ├── sentences.json          # Sentence embeddings
│   └── testcases.json          # Test case definitions
└── 📚 docs/
    ├── STARTUP_GUIDE.md
    ├── WORKFLOW_GUIDE.md
    ├── GEMINI_SETUP.md
    └── FIXES_SUMMARY.md
```

---

## 🏗️ Architecture

### Knowledge Base Pipeline

```
Documents → HTML Parser → TF-IDF Vectorizer → Grounded KB
                                             ↓
HTML Elements → Feature Extraction → Test Case Generator
                                             ↓
                      ┌──────────────────────┴──────────────────────┐
                      ↓                                              ↓
            Deterministic Generator                         LLM Generator
                      ↓                                              ↓
                 Selenium Scripts ←────────────────────────────────────
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/ingest/upload-doc` | POST | Upload documentation |
| `/ingest/upload-html` | POST | Upload HTML files |
| `/kb/build` | POST | Build knowledge base |
| `/kb/query` | POST | Query knowledge base |
| `/vector/build` | POST | Build vector KB |
| `/scripts/generate` | POST | Generate test scripts |
| `/scripts/generate-llm` | POST | LLM-powered generation |

---

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `GEMNAI_API_KEY` | ✅ | Gemini API key | - |
| `GEMNAI_MODEL` | ❌ | Gemini model | `gemini-2.5-flash` |
| `OPENAI_API_KEY` | ❌ | OpenAI API key | - |
| `OPENAI_MODEL` | ❌ | OpenAI model | `gpt-4` |

### Advanced Options

Edit `backend/config.py` to customize:
- Data directory paths
- Model parameters
- Vectorizer settings
- Script templates

---

## 🧪 Testing

### Verify Gemini Integration

```bash
python test_gemini.py
```

### Run Generated Scripts

```bash
# Navigate to scripts directory
cd data/scripts

# Run specific test
python test_login_flow.py
```

---

## 🐛 Troubleshooting

<details>
<summary><b>Backend Connection Issues</b></summary>

**Symptom**: UI can't reach backend

**Solution**:
```bash
# Ensure backend is running
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

# Check if port 8000 is available
netstat -ano | findstr :8000  # Windows
lsof -i :8000                  # Mac/Linux
```
</details>

<details>
<summary><b>No Test Cases Generated</b></summary>

**Symptom**: 0 test cases after generation

**Solution**:
1. Verify HTML and documentation are uploaded
2. Rebuild knowledge base
3. Check console logs for errors
4. Ensure files contain relevant test information
</details>

<details>
<summary><b>LLM API Errors</b></summary>

**Symptom**: Script generation fails

**Solution**:
1. Verify `.env` file contains valid API keys
2. Restart backend after updating `.env`
3. Check API quota and billing
4. Run `python test_gemini.py` for diagnostics
</details>

<details>
<summary><b>Selenium Execution Failures</b></summary>

**Symptom**: Generated scripts don't run

**Solution**:
1. Ensure ChromeDriver is installed
2. Update Selenium: `pip install --upgrade selenium`
3. Check script for hardcoded URLs
4. Review browser compatibility
</details>

---

## 📚 Documentation

- 📖 [Startup Guide](STARTUP_GUIDE.md) - Detailed setup instructions
- 🔄 [Workflow Guide](WORKFLOW_GUIDE.md) - End-to-end usage tutorial
- 🤖 [Gemini Setup](GEMINI_SETUP.md) - AI integration guide
- 🔧 [Technical Summary](FIXES_SUMMARY.md) - Architecture deep-dive
- ⚡ [Quick Reference](QUICK_START.md) - Command cheatsheet

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/amazing-feature`)
3. 💬 Commit changes (`git commit -m 'Add amazing feature'`)
4. 📤 Push to branch (`git push origin feature/amazing-feature`)
5. 🎉 Open a Pull Request

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run linters
flake8 backend/
black backend/

# Run type checks
mypy backend/
```

---

## 🗺️ Roadmap

- [ ] Multi-browser support (Firefox, Safari)
- [ ] CI/CD integration templates
- [ ] Test result analytics dashboard
- [ ] Visual regression testing
- [ ] Parallel execution support
- [ ] Cloud deployment guides
- [ ] API test generation
- [ ] Mobile app testing support

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- FastAPI for the robust backend framework
- Streamlit for the beautiful UI framework
- Google Gemini for AI capabilities
- Selenium for web automation
- The open-source community

---

## 📞 Support

- 📧 Email: support@oceanai.dev
- 💬 Discord: [Join our community](https://discord.gg/oceanai)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/OceanAI/issues)
- 📖 Docs: [Documentation Portal](https://docs.oceanai.dev)

---

<div align="center">

**Made with ❤️ by the OceanAI Team**

⭐ Star us on GitHub if OceanAI helped you automate testing!

[⬆ Back to Top](#-oceanai---intelligent-qa-automation-platform)

</div>
