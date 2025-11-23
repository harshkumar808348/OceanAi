#!/usr/bin/env python
"""Quick test to verify Gemini API works with the LLM client."""

import os
import sys
from pathlib import Path

# Load .env
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)

gem_key = os.environ.get('GEMNAI_API_KEY')
if not gem_key:
    print("❌ GEMNAI_API_KEY not found in .env")
    sys.exit(1)

print(f"✅ Found GEMNAI_API_KEY: {gem_key[:20]}...")

try:
    import google.generativeai as genai
    print("✅ google.generativeai imported successfully")
except Exception as e:
    print(f"❌ Failed to import google.generativeai: {e}")
    sys.exit(1)

try:
    genai.configure(api_key=gem_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    # Simple test prompt
    response = model.generate_content("Say 'Testing Gemini integration' in one short sentence.")
    
    if hasattr(response, 'text'):
        text = response.text
    else:
        text = str(response)
    
    print(f"✅ Gemini API call successful")
    print(f"   Response: {text[:100]}...")
    print("\n✅ All checks passed! Gemini is ready to use.")
    
except Exception as e:
    print(f"❌ Gemini API call failed: {e}")
    sys.exit(1)
