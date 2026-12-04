"""Runtime configuration, read from environment variables (or a .env file)."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv() -> None:
    env_file = ROOT / ".env"
    if not env_file.exists() or os.environ.get("VELAN_IGNORE_DOTENV"):   # tests never use real keys
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()

DOMAINS_DIR = ROOT / "domains"
WEB_DIR = ROOT / "web"
DATA_DIR = Path(os.environ.get("VELAN_DATA_DIR", ROOT / "data"))
DB_PATH = DATA_DIR / "velan.db"

def _secret(name: str) -> str:
    """Empty or placeholder values (copied from .env.example) count as "not set"."""
    value = os.environ.get(name, "").strip()
    return "" if not value or value.lower().startswith("your-") else value


ANTHROPIC_API_KEY = _secret("ANTHROPIC_API_KEY")
MODEL = os.environ.get("VELAN_MODEL", "claude-opus-5-5")
# "claude" uses the Claude API; "offline" uses the rule-based agent; "auto" picks.
AGENT_MODE = os.environ.get("VELAN_AGENT", "auto")

SARVAM_API_KEY = _secret("SARVAM_API_KEY")
# Wispr Flow API (exclusive access: https://platform.wisprflow.ai). First choice for speech-to-text.
WISPR_API_KEY = _secret("WISPR_API_KEY")
WISPR_API_URL = os.environ.get("WISPR_API_URL", "https://platform-api.wisprflow.ai/api/v1/dash/api")

ENABLED_DOMAINS = [
    d.strip() for d in os.environ.get("VELAN_DOMAINS", "farmer,citizen").split(",") if d.strip()
]

LANGUAGES = {
    "ta": {"name": "தமிழ்", "bcp47": "ta-IN"},
    "hi": {"name": "हिन्दी", "bcp47": "hi-IN"},
    "en": {"name": "English", "bcp47": "en-IN"},
}
DEFAULT_LANG = "ta"


# Sarvam chat (docs.sarvam.ai): "sarvam-105b-conversations" is tuned for real-time dialogue
SARVAM_CHAT_MODEL = os.environ.get("VELAN_SARVAM_MODEL", "sarvam-105b-conversations")
# how long a farmer waits for the AI answer before Velan answers that turn offline instead
ANSWER_SECONDS = float(os.environ.get("VELAN_ANSWER_SECONDS", "8"))
# Sarvam voices cost about ₹1 a reply (Bulbul v3), so they are off unless asked for; the phone's voice is free
SARVAM_VOICE = os.environ.get("VELAN_SARVAM_VOICE", "").lower() in ("1", "true", "yes", "on")
# Bhashini (dashboard.bhashini.co.in, free after approval): fallback for listening and speaking
BHASHINI_USER_ID = _secret("BHASHINI_USER_ID")
BHASHINI_API_KEY = _secret("BHASHINI_API_KEY")
BHASHINI_PIPELINE_ID = os.environ.get("BHASHINI_PIPELINE_ID", "").strip()
SPEECH_SECONDS = float(os.environ.get("VELAN_SPEECH_SECONDS", "6"))   # per speech service, before trying the next
# daily limits on paid AI calls (a public link must not run up the bill); -1 means no limit
AI_TURNS_PER_VISITOR = int(os.environ.get("VELAN_AI_TURNS_PER_VISITOR", "30"))
AI_TURNS_TOTAL = int(os.environ.get("VELAN_AI_TURNS_TOTAL", "2000"))
STT_PER_VISITOR = int(os.environ.get("VELAN_STT_PER_VISITOR", "60"))
STT_TOTAL = int(os.environ.get("VELAN_STT_TOTAL", "3000"))


def use_sarvam_chat() -> bool:
    """VELAN_AGENT=sarvam, or auto with a Sarvam key and no Claude key."""
    if AGENT_MODE == "sarvam":
        return bool(SARVAM_API_KEY)
    return AGENT_MODE == "auto" and bool(SARVAM_API_KEY) and not ANTHROPIC_API_KEY


def use_claude() -> bool:
    if AGENT_MODE == "offline":
        return False
    if AGENT_MODE == "claude":
        return True
    return bool(ANTHROPIC_API_KEY)
