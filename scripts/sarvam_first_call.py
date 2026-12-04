"""First call to Sarvam's chat API: one Tamil question to sarvam-105b-conversations.

    python scripts/sarvam_first_call.py

Reads SARVAM_API_KEY from the environment, or from the project's .env file if it isn't set.
The key is never printed.
"""
import os
from pathlib import Path

from sarvamai import SarvamAI


def api_key() -> str:
    if os.environ.get("SARVAM_API_KEY"):
        return os.environ["SARVAM_API_KEY"]
    env = Path(__file__).resolve().parent.parent / ".env"
    for line in env.read_text(encoding="utf-8").splitlines() if env.exists() else []:
        name, _, value = line.partition("=")
        if name.strip() == "SARVAM_API_KEY" and value.strip():
            return value.strip()
    raise SystemExit("SARVAM_API_KEY is not set (put it in .env or the environment)")


client = SarvamAI(api_subscription_key=api_key())
response = client.chat.completions(
    model="sarvam-105b-conversations",
    messages=[
        {"role": "system", "content": "You are Velan, a friendly helper for farmers in Tamil Nadu. Reply in Tamil, in two short sentences."},
        {"role": "user", "content": "என் தென்னை மரத்துக்கு எப்போது உரம் போட வேண்டும்?"},
    ],
)
print("model:", response.model)
print("reply:", response.choices[0].message.content)
print("tokens:", response.usage)
