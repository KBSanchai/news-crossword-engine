"""One day's news from the Guardian Open Platform: dated, full text, same source for every day."""
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from . import config

SECTIONS = {
    "sports": ["sport", "football"],
    "entertainment": ["film", "music", "tv-and-radio", "culture", "stage"],
    "current_affairs": ["politics", "business", "technology"],
}
ARTICLES = 8       # wanted per topic
MIN_ARTICLES = 3   # fewer than this is too little to write from
TRIES = 4
MAX_BODY = 5000   # creator and player both get this same trimmed text
SKIP = re.compile(r"\blive\b|as it happened|podcast|\bquiz\b|crossword|in pictures|obituar", re.I)


def plain(text):
    return unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()


def tokens(text):
    """Upper-case words, with 's removed, so KOHLI matches "Kohli's"."""
    text = plain((text or "").replace("\u2019", "'"))
    return {re.sub(r"'S$", "", t.upper()).replace("'", "") for t in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text)}


def _get(url):
    """Asks again after a network problem, a rate limit or a server error. Never shows the URL: it holds the key."""
    for attempt in range(TRIES):
        if attempt:
            time.sleep(2 ** attempt)             # 2, 4, then 8 seconds
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)["response"]["results"]
        except urllib.error.HTTPError as e:
            problem = f"HTTP {e.code}"
            if e.code in (401, 403):
                raise SystemExit(f"The Guardian API refused the key ({problem}). Check GUARDIAN_API_KEY in .env.") from None
            if e.code != 429 and e.code < 500:
                break                            # asking again would not help
        except (OSError, ValueError, KeyError, TypeError) as e:
            problem = type(e).__name__
    raise SystemExit(f"Could not get news from the Guardian ({problem}). Wait a little, then run the same command again.")


def _fetch(topic, day):
    q = urllib.parse.urlencode({
        "section": "|".join(SECTIONS[topic]), "from-date": day, "to-date": day, "use-date": "published",
        "order-by": "newest", "page-size": 50, "show-fields": "bodyText", "api-key": config.GUARDIAN_KEY})
    results = _get(f"https://content.guardianapis.com/search?{q}")
    groups = {s: [] for s in SECTIONS[topic]}
    for a in results:
        body = (a.get("fields") or {}).get("bodyText") or ""
        if (a.get("type") != "article" or a["webPublicationDate"][:10] != day
                or len(body) < 800 or SKIP.search(a["webTitle"])):
            continue
        groups.setdefault(a["sectionId"], []).append(
            {"topic": topic, "title": a["webTitle"], "url": a["webUrl"], "published_date": day,
             "body": body[:MAX_BODY]})
    picked = []                      # round-robin, so one section cannot fill the topic
    while len(picked) < ARTICLES and any(groups.values()):
        for g in groups.values():
            if g and len(picked) < ARTICLES:
                picked.append(g.pop(0))
    return picked


def load(day):
    f = config.RUNS / "news" / f"{day}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    if day >= datetime.now(timezone.utc).date().isoformat():
        raise SystemExit(f"{day} is not over yet (UTC), so its news is incomplete.")
    if not config.GUARDIAN_KEY:
        raise SystemExit("GUARDIAN_API_KEY is missing. Copy .env.example to .env and fill it in.")
    articles = [a for t in config.TOPICS for a in _fetch(t, day)]
    for t in config.TOPICS:
        n = sum(a["topic"] == t for a in articles)
        if n < MIN_ARTICLES:
            raise SystemExit(f"Too little {t} news on {day}. Choose other days with --end.")
        if n < ARTICLES:
            print(f"Note: only {n} of {ARTICLES} {t} articles on {day}.")
    for i, a in enumerate(articles):
        a["id"] = i
    f.parent.mkdir(parents=True, exist_ok=True)
    part = f.with_suffix(".part")    # rename at the end, so a stopped run cannot leave half a file
    part.write_text(json.dumps(articles, ensure_ascii=False, indent=1), encoding="utf-8")
    part.replace(f)
    return articles
