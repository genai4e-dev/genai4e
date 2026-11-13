"""A streaming terminal chatbot on Genai4E, using the standard OpenAI SDK.

    pip install -r requirements.txt
    export GENAI4E_KEY=gk_...          # from the project page in the Portal
    python chat.py

Genai4E gives every project an OpenAI-compatible endpoint, so the only Genai4E-specific line is
the base_url. Each message is checked against the project's limits and budget, and shows up in the
project's Activity with its tokens and cost.
"""

import os
import sys

from openai import OpenAI

URL = os.environ.get("GENAI4E_URL", "http://localhost:8080").rstrip("/")
PROJECT = os.environ.get("GENAI4E_PROJECT", "support-bot")
MODEL = os.environ.get("GENAI4E_MODEL", "demo-fast")
KEY = os.environ.get("GENAI4E_KEY")
if not KEY:
    sys.exit("Set GENAI4E_KEY to a key from your project's page in the Portal (gk_...).")

client = OpenAI(base_url=f"{URL}/v1/projects/{PROJECT}", api_key=KEY)
history = [{"role": "system", "content": "You are a helpful, concise assistant."}]

print(f"Chatting with {MODEL} in project {PROJECT}. Empty line or Ctrl+C to quit.")
while True:
    try:
        question = input("\nyou> ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if not question:
        break
    history.append({"role": "user", "content": question})
    print("bot> ", end="", flush=True)
    answer = ""
    stream = client.chat.completions.create(model=MODEL, messages=history, stream=True)
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            answer += chunk.choices[0].delta.content
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()
    history.append({"role": "assistant", "content": answer})
