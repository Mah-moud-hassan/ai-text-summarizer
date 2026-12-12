"""
Extractive Text Summarizer (pure Python, no external NLP downloads).

How it works
------------
1. Split the text into sentences.
2. Tokenize each sentence into words and remove stopwords
   (English and Arabic lists are included).
3. Count word frequencies across the whole text and normalize
   them by the frequency of the most common word.
4. Score every sentence by the average weight of its words,
   with a small bonus for the first and last sentences
   (they usually carry the main idea and the conclusion).
5. Pick the highest-scoring sentences and return them in their
   original order so the summary reads naturally.

This is classic frequency-based extractive summarization:
the summary is built from the author's own sentences, so it
never invents information that is not in the original text.
"""

import math
import re
from collections import Counter

ENGLISH_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an",
    "and", "any", "are", "aren't", "as", "at", "be", "because", "been",
    "before", "being", "below", "between", "both", "but", "by", "can",
    "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't",
    "doing", "don't", "down", "during", "each", "few", "for", "from",
    "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having",
    "he", "her", "here", "hers", "herself", "him", "himself", "his", "how",
    "i", "if", "in", "into", "is", "isn't", "it", "its", "itself", "let's",
    "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not",
    "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shan't", "she", "should",
    "shouldn't", "so", "some", "such", "than", "that", "the", "their",
    "theirs", "them", "themselves", "then", "there", "these", "they",
    "this", "those", "through", "to", "too", "under", "until", "up", "very",
    "was", "wasn't", "we", "were", "weren't", "what", "when", "where",
    "which", "while", "who", "whom", "why", "will", "with", "won't",
    "would", "wouldn't", "you", "your", "yours", "yourself", "yourselves",
    "also", "one", "two", "first", "many", "much", "well", "often",
}

ARABIC_STOPWORDS = {
    "في", "من", "إلى", "على", "أن", "إن", "ما", "لا", "لم", "لن", "هو",
    "هي", "كان", "كانت", "يكون", "تكون", "هذا", "هذه", "ذلك", "تلك",
    "التي", "الذي", "مع", "عن", "بعد", "قبل", "عند", "لدى", "بين",
    "غير", "أي", "كل", "أيضا", "أيضاً", "قد", "لقد", "ثم", "أو", "و",
    "يا", "ذو", "ذات", "نحو", "لدى", "لدي", "عليه", "عليها", "فيه",
    "فيها", "منه", "منها", "به", "بها", "له", "لها", "هم", "هن",
    "نحن", "أنت", "أنتم", "أنا", "إذ", "إذا", "لو", "كي", "حتى",
    "منذ", "خلال", "أمام", "وراء", "تحت", "فوق", "دون", "لدى",
    "أصبح", "بات", "ظل", "ليس", "ليست", "ما زال", "يتم", "تم",
}

STOPWORDS = ENGLISH_STOPWORDS | ARABIC_STOPWORDS

# Sentence-ending punctuation for English and Arabic text.
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?؟…])\s+|\n+")
# Words: Latin letters or Arabic letters (diacritics are stripped first).
_WORD = re.compile(r"[a-zA-Z]+|[\u0621-\u064A]+")
_ARABIC_DIACRITICS = re.compile(r"[\u064B-\u0652\u0640]")


def split_sentences(text):
    """Split raw text into a list of clean sentences."""
    parts = _SENTENCE_SPLIT.split(text.strip())
    sentences = []
    for part in parts:
        sentence = " ".join(part.split()).strip()
        # Keep only pieces that contain at least two words.
        if len(tokenize(sentence)) >= 2:
            sentences.append(sentence)
    return sentences


def tokenize(text):
    """Lowercase word tokenization for English and Arabic text."""
    text = _ARABIC_DIACRITICS.sub("", text.lower())
    return _WORD.findall(text)


def content_words(text):
    """Tokens with stopwords and very short words removed."""
    return [w for w in tokenize(text) if w not in STOPWORDS and len(w) > 2]


def word_frequencies(sentences):
    """Normalized word weights: count / count of the most common word."""
    counter = Counter()
    for sentence in sentences:
        counter.update(content_words(sentence))
    if not counter:
        return {}, counter
    max_count = max(counter.values())
    weights = {word: count / max_count for word, count in counter.items()}
    return weights, counter


def score_sentences(sentences, weights):
    """
    Score = average word weight in the sentence
            + small position bonus for the first / last sentence.
    Averaging (instead of summing) stops long sentences from
    winning just because they contain more words.
    """
    scores = []
    total = len(sentences)
    for index, sentence in enumerate(sentences):
        words = content_words(sentence)
        if not words:
            scores.append(0.0)
            continue
        score = sum(weights.get(word, 0.0) for word in words) / len(words)
        if index == 0:
            score *= 1.15          # opening sentence: main idea
        elif index == total - 1:
            score *= 1.05          # closing sentence: conclusion
        scores.append(score)
    return scores


def summarize(text, ratio=0.3, max_sentences=None):
    """
    Summarize `text`, keeping roughly `ratio` of its sentences.

    Returns a dict with the summary, the selected sentences with
    their scores, top keywords, and reading statistics.
    """
    if not text or not text.strip():
        raise ValueError("Please enter some text to summarize.")

    sentences = split_sentences(text)
    if len(sentences) < 3:
        raise ValueError(
            "The text is too short to summarize. "
            "Please enter at least 3 sentences."
        )

    ratio = min(max(float(ratio), 0.1), 0.9)
    keep = max(1, math.ceil(len(sentences) * ratio))
    if max_sentences:
        keep = min(keep, int(max_sentences))
    keep = min(keep, len(sentences))

    weights, counter = word_frequencies(sentences)
    scores = score_sentences(sentences, weights)

    # Rank sentences by score, then restore the original order.
    ranked = sorted(range(len(sentences)), key=lambda i: scores[i], reverse=True)
    chosen = sorted(ranked[:keep])
    summary_sentences = [sentences[i] for i in chosen]
    summary = " ".join(summary_sentences)

    original_words = len(tokenize(text))
    summary_words = len(tokenize(summary))
    keywords = [word for word, _ in counter.most_common(8)]

    return {
        "summary": summary,
        "sentences": [
            {"text": sentences[i], "score": round(scores[i], 4), "index": i}
            for i in chosen
        ],
        "all_sentences": [
            {"text": s, "score": round(scores[i], 4), "selected": i in chosen}
            for i, s in enumerate(sentences)
        ],
        "keywords": keywords,
        "stats": {
            "original_sentences": len(sentences),
            "summary_sentences": len(summary_sentences),
            "original_words": original_words,
            "summary_words": summary_words,
            "compression": round(100 * (1 - summary_words / max(original_words, 1)), 1),
            "reading_time_saved_sec": round((original_words - summary_words) / 200 * 60),
        },
    }
