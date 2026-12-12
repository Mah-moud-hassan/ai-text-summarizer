"""Run from the project root:  python tests/test_summarizer.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from summarizer import split_sentences, summarize, tokenize

ENGLISH = (
    "Cats are small domestic animals that many people keep as pets. "
    "Cats sleep for long hours during the day. "
    "Dogs are loyal animals that enjoy walking with their owners. "
    "Cats clean themselves carefully with their tongues. "
    "Many families love cats because cats are quiet and independent."
)

ARABIC = (
    "الذكاء الاصطناعي تقنية حديثة غيرت حياة الإنسان. "
    "يساعد الذكاء الاصطناعي الأطباء في اكتشاف الأمراض مبكرا. "
    "تستخدم الشركات الذكاء الاصطناعي في تحليل البيانات. "
    "يثير الذكاء الاصطناعي أسئلة حول الخصوصية والوظائف. "
    "يعتمد مستقبل الذكاء الاصطناعي على حكمة الإنسان."
)


def test_sentence_splitting():
    assert len(split_sentences(ENGLISH)) == 5
    assert len(split_sentences(ARABIC)) == 5


def test_english_summary():
    result = summarize(ENGLISH, ratio=0.4)
    assert result["stats"]["summary_sentences"] == 2
    assert "cats" in result["keywords"]
    # Summary sentences must come from the original text (extractive).
    for sentence in result["sentences"]:
        assert sentence["text"] in ENGLISH


def test_arabic_summary():
    result = summarize(ARABIC, ratio=0.4)
    assert result["stats"]["summary_sentences"] == 2
    assert result["keywords"], "Arabic keywords should be extracted"


def test_short_text_rejected():
    try:
        summarize("Only one sentence here.")
    except ValueError:
        return
    raise AssertionError("short text should raise ValueError")


def test_tokenize():
    assert tokenize("Hello, World!") == ["hello", "world"]


if __name__ == "__main__":
    test_sentence_splitting()
    test_english_summary()
    test_arabic_summary()
    test_short_text_rejected()
    test_tokenize()
    print("All summarizer tests passed.")
    print("\nEnglish demo summary:")
    print(summarize(ENGLISH, ratio=0.4)["summary"])
    print("\nArabic demo summary:")
    print(summarize(ARABIC, ratio=0.4)["summary"])
