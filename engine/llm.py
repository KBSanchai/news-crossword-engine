"""One JSON call to any OpenAI-compatible endpoint, with pacing, retries and a disk cache.

The cache means that a run stopped by a quota error can simply be started again:
finished calls are replayed and only the missing ones are sent.
"""
import hashlib
import http.client
import json
import re
import time
import urllib.error
import urllib.request

from . import config

TRIES = 6
LONGEST_WAIT = 90     # seconds; if the service asks for more, stop and let the user run it again later
_last = float("-inf")


def _parse(text):
    a, b = text.find("{"), text.rfind("}")
    data = json.loads(text[a:b + 1])
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    return data


def _hide(text):
    """Services sometimes repeat the key, or part of it, in an error. Never print it."""
    for key in (config.API_KEY, config.GUARDIAN_KEY):
        if key:
            text = text.replace(key, "[key hidden]")
    return re.sub(r"(?:Bearer\s+|\bsk-|\bAIza|\bAQ\.)[\w.*~+/=-]+", "[key hidden]", text)


def _asked_wait(headers, text):
    """Seconds the service told us to wait, or None. Gemini writes it in the body, others in a header."""
    value = (headers.get("Retry-After") if headers else None) or ""
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*", value) or re.search(r'"retryDelay":\s*"(\d+(?:\.\d+)?)s"', text)
    return float(m.group(1)) if m else None


def _pace():
    """Keeps requests at least 60/RPM seconds apart. Retries are requests too, so they also wait here."""
    global _last
    time.sleep(max(0, _last + 60 / config.RPM - time.monotonic()))
    _last = time.monotonic()


def _read(f):
    """A saved reply, or None if there is none or the file is damaged."""
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def ask(role, system, user, temperature=None):
    """role is 'creator' or 'player'. Returns a dict."""
    creator = role == "creator"
    model = config.CREATOR_MODEL if creator else config.PLAYER_MODEL
    if temperature is None:
        temperature = config.CREATOR_TEMPERATURE if creator else config.PLAYER_TEMPERATURE
    body = {"model": model, "temperature": temperature,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    cache = config.RUNS / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    # The name depends on everything that is sent, so a changed prompt or model is never answered from an old file.
    f = cache / (hashlib.sha256(json.dumps([config.BASE_URL, body], sort_keys=True).encode()).hexdigest()[:24] + ".json")
    saved = _read(f)
    if saved is not None:
        return saved
    if not config.API_KEY:
        raise SystemExit("LLM_API_KEY is missing. Copy .env.example to .env and fill it in.")

    error = ""
    for attempt in range(TRIES):
        _pace()
        req = urllib.request.Request(config.BASE_URL.rstrip("/") + "/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json", "Authorization": f"Bearer {config.API_KEY}"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = _parse(json.load(r)["choices"][0]["message"]["content"] or "")
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "ignore")
            error = f"HTTP {e.code}: {_hide(text)[:400]}"    # hide first: cutting first could leave half a key
            if e.code == 400 and "response_format" in body:
                body.pop("response_format")      # some services do not know this option
                continue
            if e.code in (400, 401, 403, 404):
                break                            # asking again would not help
            wait = _asked_wait(e.headers, text)
            if wait is None:
                wait = min(60, 8 * 2 ** attempt)
            if wait > LONGEST_WAIT or "PerDay" in text:
                break                            # a daily quota: retrying now only wastes time
        except (ValueError, KeyError, IndexError, TypeError, OSError, http.client.HTTPException) as e:
            error, wait = _hide(f"{type(e).__name__}: {e}"), 2
        else:
            part = f.with_suffix(".part")        # rename at the end, so a stopped run cannot leave half a file
            part.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            part.replace(f)
            return data
        if attempt < TRIES - 1:
            time.sleep(wait)
    raise SystemExit(f"\nThe {role} model ({model}) could not answer.\n{error}\n"
                     "Fix the cause, or wait for the quota to reset, then run the same command again. "
                     "Finished calls are cached.")
