import httpx

from app import dictionary
from app.models import Word

SAMPLE = [{
    "word": "analyse", "phonetic": "/ˈæn.əl.aɪz/",
    "phonetics": [{"text": "/ˈæn.əl.aɪz/", "audio": "https://x/analyse-us.mp3"},
                  {"audio": "https://x/analyse-uk.mp3"}],
    "meanings": [{"partOfSpeech": "verb", "synonyms": ["examine"],
                  "definitions": [{"definition": "To examine in detail.", "example": "They analysed the data.",
                                   "synonyms": ["study"]}]}],
}]


def test_parse_entries_prefers_uk_audio_and_collects_synonyms():
    info = dictionary.parse_entries(SAMPLE)
    assert info["ipa"] == "/ˈæn.əl.aɪz/"
    assert info["audio_url"].endswith("-uk.mp3")
    assert info["meanings"][0] == {
        "pos": "verb", "definition": "To examine in detail.", "example": "They analysed the data."}
    assert info["synonyms"] == ["examine", "study"]


def test_enrich_caches_and_survives_errors(session):
    calls = []

    def handler(req):
        calls.append(req.url.path)
        if req.url.path.endswith("/broken"):
            return httpx.Response(500)
        if req.url.path.endswith("/zzz"):
            return httpx.Response(404, json={})
        return httpx.Response(200, json=SAMPLE)

    words = [Word(headword=h, sublist=1, rank=i) for i, h in enumerate(["analyse", "zzz", "broken"])]
    session.add_all(words)
    session.commit()
    client = httpx.Client(transport=httpx.MockTransport(handler))
    assert dictionary.enrich(session, words, client) == 2
    assert words[0].ipa and words[1].enriched_at and words[2].enriched_at is None
    calls.clear()
    dictionary.enrich(session, words, client)
    assert calls == ["/api/v2/entries/en/broken"]  # cached words are not fetched again
