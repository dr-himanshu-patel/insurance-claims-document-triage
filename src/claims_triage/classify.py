"""Claim-type classifier: multinomial Naive Bayes over word counts.

Small, fast, interpretable — a reasonable first model for intake
triage, and a fair baseline before reaching for a transformer.
Confidence comes from the posterior, which the routing layer uses:
low-confidence claims go to a human instead of being auto-filed
under the wrong type.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from .data import CLAIM_TYPES

_TOKEN = re.compile(r"[a-z]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


class NaiveBayesClassifier:
    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha
        self.class_counts: Counter = Counter()
        self.word_counts: dict[str, Counter] = defaultdict(Counter)
        self.vocab: set[str] = set()

    def fit(self, texts: list[str], labels: list[str]) -> "NaiveBayesClassifier":
        for text, label in zip(texts, labels):
            self.class_counts[label] += 1
            words = tokenize(text)
            self.word_counts[label].update(words)
            self.vocab.update(words)
        return self

    def predict_proba(self, text: str) -> dict[str, float]:
        words = [w for w in tokenize(text) if w in self.vocab]
        total_docs = sum(self.class_counts.values())
        log_probs: dict[str, float] = {}
        for label in CLAIM_TYPES:
            log_p = math.log(self.class_counts[label] / total_docs)
            denom = (sum(self.word_counts[label].values())
                     + self.alpha * len(self.vocab))
            for word in words:
                log_p += math.log(
                    (self.word_counts[label][word] + self.alpha) / denom)
            log_probs[label] = log_p
        peak = max(log_probs.values())
        exps = {k: math.exp(v - peak) for k, v in log_probs.items()}
        total = sum(exps.values())
        return {k: v / total for k, v in exps.items()}

    def predict(self, text: str) -> tuple[str, float]:
        probs = self.predict_proba(text)
        label = max(probs, key=probs.get)
        return label, probs[label]
