"""Quick test to verify Groq AI insights are working."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
os.chdir(os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

key = os.getenv("GROQ_API_KEY", "")
print(f"GROQ_API_KEY set: {bool(key and key != 'your_groq_api_key_here')}")
print(f"Key prefix: {key[:10]}...")

import httpx
print("\nTesting Groq Cloud API...")
try:
    response = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": "Say hello in 5 words"}], "max_tokens": 50},
        timeout=15.0,
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Groq response: {data['choices'][0]['message']['content']}")
        print("\n=== GROQ AI IS WORKING ===")
    else:
        print(f"Error: {response.text}")
        print("\n=== GROQ AI NOT WORKING - Check your API key ===")
except Exception as e:
    print(f"Connection error: {e}")
    print("\n=== GROQ AI NOT WORKING - Network issue ===")
