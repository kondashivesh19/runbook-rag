"""Search a support handbook and return verbatim, cited answers."""

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

HANDBOOK = Path(__file__).with_name("handbook")
MIN_SCORE = 0.25
MIN_TERM_COVERAGE = 0.50


@dataclass(frozen=True)
class Passage:
    source: str
    heading: str
    text: str

    @property
    def reference(self):
        anchor = re.sub(r"[^\w -]", "", self.heading.lower()).replace(" ", "-")
        return f"{self.source}#{anchor}"


def load_handbook(directory):
    return [
        Passage(f"handbook/{path.name}", heading, body.strip())
        for path in sorted(directory.glob("*.md"))
        for section in re.split(r"^## ", path.read_text(), flags=re.MULTILINE)[1:]
        for heading, _, body in [section.partition("\n")]
        if body.strip()
    ]


def terms(value):
    return set(re.findall(r"[a-z0-9]+", value.lower())) - ENGLISH_STOP_WORDS


def term_coverage(question, passage):
    query_terms = terms(question)
    passage_terms = terms(f"{passage.heading} {passage.text}")
    if not query_terms:
        return 0.0
    supported = sum(
        term in passage_terms
        or (
            len(term) >= 4
            and any(
                abs(len(term) - len(word)) <= 2 and SequenceMatcher(None, term, word).ratio() >= 0.8
                for word in passage_terms
            )
        )
        for term in query_terms
    )
    return supported / len(query_terms)


class HandbookIndex:
    def __init__(self, directory=HANDBOOK):
        self.passages = load_handbook(directory)
        if not self.passages:
            raise ValueError("The handbook contains no indexed sections")
        documents = [f"{item.heading} {item.heading} {item.text}" for item in self.passages]
        self.word = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1)
        self.word_matrix = self.word.fit_transform(documents)
        self.char_matrix = self.char.fit_transform(documents)

    def search(self, question, limit=3, hybrid=True):
        word = (self.word_matrix @ self.word.transform([question]).T).toarray().ravel()
        if hybrid:
            characters = (self.char_matrix @ self.char.transform([question]).T).toarray().ravel()
            scores = 0.55 * word + 0.45 * characters
        else:
            scores = word
        order = np.argsort(-scores, kind="stable")[:limit]
        return [
            (self.passages[index], float(scores[index])) for index in order if scores[index] > 0
        ]

    def answer(self, question):
        ranked = self.search(question, limit=1)
        abstain = {"status": "insufficient_evidence", "answer": None, "citations": []}
        if not ranked:
            return abstain
        best, score = ranked[0]
        coverage = term_coverage(question, best)
        # Recover short typo-heavy queries when all their terms match fuzzily.
        fuzzy_match = len(terms(question)) >= 2 and coverage == 1.0 and score >= 0.12
        if coverage < MIN_TERM_COVERAGE or (score < MIN_SCORE and not fuzzy_match):
            return abstain
        return {
            "status": "answered",
            "answer": best.text,
            "citations": [
                {
                    "reference": best.reference,
                    "heading": best.heading,
                    "retrieval_score": round(score, 4),
                }
            ],
        }
