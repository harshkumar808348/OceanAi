import os
import logging
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except Exception:
    pass

# Import routers
from .routes_ingest import router as ingest_router
from .routes_kb import router as kb_router
from .routes_vector import router as vector_router
from .routes_scripts import router as scripts_router

app = FastAPI(title='Testing Brain Backend')

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://oceanai-vvrfdybgrlbf79rramefzk.streamlit.app",
        "http://localhost:8501",
        "*"  # Remove this in production, only for testing
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get('/')
def root():
    return RedirectResponse(url='/docs')


# include modular routers
app.include_router(ingest_router)
app.include_router(kb_router)
app.include_router(vector_router)
app.include_router(scripts_router)
