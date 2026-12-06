"""Word enrichment from the free Dictionary API (https://dictionaryapi.dev). Results are cached in the DB."""
from datetime import UTC, datetime

import httpx
from sqlalchemy.orm import Session

from .models import Word

API = "https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
MAX_MEANINGS = 4


def parse_entries(entries: list[dict]) -> dict:
    """Turn the API JSON into {ipa, audio_url, meanings, synonyms}."""
    ipa, audio, meanings, synonyms = "", "", [], []
    for e in entries:
        for p in e.get("phonetics", []):
            if not ipa and p.get("text"):
                ipa = p["text"]
            a = p.get("audio") or ""
            if a and (not audio or "-uk" in a):  # prefer British audio when available
                audio = a
        ipa = ipa or e.get("phonetic", "")
        for m in e.get("meanings", []):
            synonyms += m.get("synonyms", [])
            for d in m.get("definitions", [])[:2]:
                synonyms += d.get("synonyms", [])
                if len(meanings) < MAX_MEANINGS:
                    meanings.append({"pos": m.get("partOfSpeech", ""), "definition": d.get("definition", ""),
                                     "example": d.get("example", "")})
    seen, uniq = set(), []
    for syn in synonyms:
        if syn not in seen:
            seen.add(syn)
            uniq.append(syn)
    return {"ipa": ipa, "audio_url": audio, "meanings": meanings, "synonyms": uniq[:8]}


def fetch(headword: str, client: httpx.Client) -> dict | None:
    r = client.get(API.format(word=headword), timeout=10)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return parse_entries(r.json())


def enrich(s: Session, words: list[Word], client: httpx.Client | None = None) -> int:
    """Fill dictionary fields for words not enriched yet. Network errors are skipped, not raised."""
    own = client is None
    client = client or httpx.Client()
    done = 0
    try:
        for w in words:
            if w.enriched_at is not None:
                continue
            try:
                info = fetch(w.headword, client)
            except httpx.HTTPError:
                continue
            if info:
                w.ipa, w.audio_url = info["ipa"], info["audio_url"]
                w.meanings, w.synonyms = info["meanings"], info["synonyms"]
            w.enriched_at = datetime.now(UTC).replace(tzinfo=None)
            done += 1
        s.commit()
    finally:
        if own:
            client.close()
    return done
