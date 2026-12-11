"""Demo: triage a few claims and show routing decisions with reasons.

Usage:
    PYTHONPATH=src python -m claims_triage.cli
"""
from __future__ import annotations

from .classify import NaiveBayesClassifier
from .data import make_corpus
from .triage import triage


def main() -> None:
    claims = make_corpus(200)
    train, test = claims[:120], claims[120:]
    classifier = NaiveBayesClassifier().fit(
        [c.text for c in train], [c.claim_type for c in train])
    for claim in test[:5]:
        predicted, confidence = classifier.predict(claim.text)
        result = triage(claim.text, predicted, confidence)
        print(f"{claim.claim_id}: {claim.text}")
        print(f"  true type: {claim.claim_type} | predicted: {predicted} "
              f"({confidence:.2f})")
        print(f"  route: {result['route']}"
              + (f" — {'; '.join(result['reasons'])}" if result["reasons"] else ""))
        print()


if __name__ == "__main__":
    main()
