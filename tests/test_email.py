from app.emailer import build_daily_email
from app.models import Word


def test_daily_email_lists_words_and_link():
    words = [Word(headword="analyse", ipa="/x/", meanings=[{"pos": "verb", "definition": "examine"}]),
             Word(headword="<b>", ipa="", meanings=[])]
    subject, text, html = build_daily_email(words, "https://app/study?key=k", "07/12/2026")
    assert "07/12/2026" in subject
    assert "1. analyse /x/ - examine" in text and "https://app/study?key=k" in text
    assert "&lt;b&gt;" in html and "<b><b></b>" not in html
