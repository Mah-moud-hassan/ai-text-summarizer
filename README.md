# Briefly — Text Summarizer

An **NLP project for the Artificial Intelligence course**: a web app that
summarizes long texts (English **or Arabic**) by automatically selecting
their most important sentences.

## How it works

The project uses **frequency-based extractive summarization**, implemented
from scratch in pure Python (`summarizer.py`) with no external NLP downloads:

1. **Sentence splitting** — the text is divided into sentences using
   English and Arabic sentence-ending punctuation (`. ! ? ؟`).
2. **Tokenization** — each sentence is broken into lowercase words;
   Arabic diacritics are stripped.
3. **Stopword removal** — common words that carry no meaning
   (*the, is, and…* / *في، من، على…*) are removed using built-in
   English and Arabic stopword lists.
4. **Word weighting** — every remaining word is weighted by its
   frequency in the text, normalized by the most frequent word.
5. **Sentence scoring** — a sentence scores the average weight of its
   words, with a small bonus for the first sentence (main idea) and
   the last sentence (conclusion). Averaging prevents long sentences
   from winning just because they contain more words.
6. **Selection** — the highest-scoring sentences (according to the
   chosen summary-length percentage) are returned **in their original
   order** so the summary reads naturally.

Because the summary is *extractive*, it is built from the author's own
sentences and never invents information that is not in the original text.

## Features

- Summarize English and Arabic text (RTL is handled automatically)
- Summary-length slider (10%–70% of the original sentences)
- Statistics: compression percentage, word/sentence counts, reading time saved
- Top keywords extracted from the text
- "How were sentences scored?" view showing every sentence and its score
- Copy or download the summary as a `.txt` file
- Built-in English and Arabic sample articles for a quick demo

## Project structure

```
ai-text-summarizer/
├── app.py                  # Flask web server (port 5002)
├── summarizer.py           # The NLP algorithm (pure Python)
├── templates/index.html    # Web interface
├── tests/test_summarizer.py
├── requirements.txt
└── START_SUMMARIZER.bat    # Double-click launcher for Windows
```

## How to run

**Easy way (Windows):** double-click `START_SUMMARIZER.bat`.

**Manual way:**

```bash
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5002> in your browser.
(Port 5002 is used so the app never clashes with other course
projects that run on Flask's default port 5000.)

## Tests

```bash
python tests/test_summarizer.py
```

Covers sentence splitting, English and Arabic summarization,
keyword extraction, and short-text validation.
