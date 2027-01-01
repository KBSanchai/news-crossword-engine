"""Settings come from environment variables or a .env file. Nothing here changes between rounds."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_env = ROOT / ".env"
if _env.exists():
    for line in _env.read_text(encoding="utf-8-sig").splitlines():   # -sig: Notepad may add a hidden mark
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


def _get(name, default=""):
    """A setting left blank in .env means "use the default"."""
    return os.getenv(name, "").strip() or default


BASE_URL = _get("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
API_KEY = _get("LLM_API_KEY")
CREATOR_MODEL = _get("CREATOR_MODEL", "gemini-3.5-flash-lite")
PLAYER_MODEL = _get("PLAYER_MODEL", "gemini-3.5-flash-lite")
GUARDIAN_KEY = _get("GUARDIAN_API_KEY")
try:
    RPM = float(_get("LLM_RPM", "9"))        # most model requests per minute
    if not 0 < RPM < float("inf"):
        raise ValueError
except ValueError:
    raise SystemExit("LLM_RPM in .env must be a number above 0, for example 9.") from None

CREATOR_TEMPERATURE = 0.7   # some variety in the clues
PLAYER_TEMPERATURE = 0      # as repeatable as the model allows

RUNS = ROOT / "runs"
TOPICS = ["sports", "entertainment", "current_affairs"]
# persona -> (topic it reads in full, misses in a row before giving up)
PERSONAS = {
    "sports_fan": ("sports", 3),
    "entertainment_fan": ("entertainment", 4),
    "current_affairs_fan": ("current_affairs", 6),
}
TARGET = (5, 6)             # words each persona should solve
SIZE, WORDS = 9, 8
PER_TOPIC = (2, 4)          # fewest and most words from one topic in a puzzle
