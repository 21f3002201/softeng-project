#!/usr/bin/env python
"""Debug embedding provider and quality."""
import requests
import json
import os
from dotenv import load_dotenv

# Load env
load_dotenv()

BASE_URL = "http://127.0.0.1:8000"

print("=" * 60)
print("Semantic Search Configuration Analysis")
print("=" * 60)

# Check environment
openai_key = os.getenv("OPENAI_API_KEY")
print(f"\nOpenAI API Key configured: {bool(openai_key and openai_key != '')}")
print(f"OpenAI Key (masked): {'***' + openai_key[-10:] if openai_key else 'NOT SET'}")

# Check health with deep OpenAI check
print("\n" + "=" * 60)
print("Deep Health Check (with OpenAI verification)...")
print("=" * 60)
try:
    response = requests.get(
        f"{BASE_URL}/ai/health",
        params={"deep_openai_check": True}
    )
    health = response.json()
    print(json.dumps(health, indent=2))
    
    embedding_provider = health.get('details', {}).get('embedding_provider')
    print(f"\n➜ Embedding Provider: {embedding_provider}")
    
    if embedding_provider == "local":
        print("⚠️  Using LOCAL embeddings (hash-based)")
        print("   This explains the unusual matching behavior.")
        print("   Configure OPENAI_API_KEY for better semantic understanding.")
    elif embedding_provider == "openai":
        print("✓ Using OpenAI embeddings (recommended)")
    elif embedding_provider == "auto":
        if health.get('openai_check_ok'):
            print("✓ Using OpenAI embeddings (auto mode with valid key)")
        else:
            print("⚠️  Auto mode: attempting to use OpenAI but failing, falls back to local")
            
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("Analysis:")
print("=" * 60)
print("""
The semantic search IS WORKING, but there's an issue with the embedding quality:

1. If using LOCAL embeddings (hash-based):
   - Results are mathematically deterministic
   - Unrelated words may have same hash signatures
   - Not suitable for real semantic understanding
   - Fix: Configure OPENAI_API_KEY in .env file

2. If using OpenAI embeddings:
   - Much better semantic understanding
   - Proper similarity scoring based on meaning
   - Requires valid OpenAI API key with credits

RECOMMENDATION:
Set up OpenAI API key for proper semantic search functionality.
""")
