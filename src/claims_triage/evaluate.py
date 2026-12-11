"""Evaluation: classification, extraction, routing safety.

The routing numbers that matter:
- Straight-through rate: share of claims automated end to end.
- Unsafe automation: claims auto-processed that should have had a
  human (incomplete, or above the amount limit). Target zero.
- Review-queue precision: of claims sent to humans, how many truly
  needed one. Low precision means adjusters waste time on clean claims.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .classify import NaiveBayesClassifier
from .data import make_corpus
from .triage import AUTO_APPROVE_LIMIT, triage


def run_evaluation(n_claims: int = 200) -> dict:
    claims = make_corpus(n_claims)
    split = int(n_claims * 0.6)
    train, test = claims[:split], claims[split:]
    classifier = NaiveBayesClassifier().fit(
        [c.text for c in train], [c.claim_type for c in train])

    correct = 0
    field_correct = field_total = 0
    straight_through = unsafe = review = review_needed = 0
    start = time.perf_counter()
    for claim in test:
        predicted, confidence = classifier.predict(claim.text)
        correct += predicted == claim.claim_type
        result = triage(claim.text, predicted, confidence)
        for key in ("policy_number", "incident_date", "amount"):
            field_total += 1
            field_correct += result["fields"][key] == getattr(claim, key)
        needs_human = (not claim.is_complete
                       or (claim.amount or 0) > AUTO_APPROVE_LIMIT)
        if result["route"] == "straight_through":
            straight_through += 1
            unsafe += needs_human
        else:
            review += 1
            review_needed += needs_human
    elapsed_ms = (time.perf_counter() - start) * 1000
    return {
        "train_claims": len(train),
        "test_claims": len(test),
        "classification_accuracy": round(correct / len(test), 3),
        "field_extraction_accuracy": round(field_correct / field_total, 3),
        "straight_through_rate": round(straight_through / len(test), 3),
        "unsafe_automations": unsafe,
        "human_review_rate": round(review / len(test), 3),
        "review_queue_precision": round(review_needed / max(review, 1), 3),
        "latency_ms_per_claim": round(elapsed_ms / len(test), 3),
    }


def write_report(metrics: dict, out_dir: str = "reports") -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "evaluation.json").write_text(json.dumps(metrics, indent=2))
    m = metrics
    lines = [
        "# Evaluation Report — Insurance Claims Document Triage",
        "",
        f"Synthetic claims: {m['train_claims']} train / {m['test_claims']} test, "
        "five claim types, realistic missing documents and fields.",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Classification accuracy | {m['classification_accuracy']:.1%} |",
        f"| Field extraction accuracy | {m['field_extraction_accuracy']:.1%} |",
        f"| Straight-through rate | {m['straight_through_rate']:.1%} |",
        f"| Unsafe automations | {m['unsafe_automations']} |",
        f"| Human review rate | {m['human_review_rate']:.1%} |",
        f"| Review-queue precision | {m['review_queue_precision']:.1%} |",
        f"| Latency/claim | {m['latency_ms_per_claim']} ms |",
        "",
        "## Reading the results",
        "",
        "- Straight-through rate is reported together with unsafe",
        "  automations: automating more is only good if nothing that",
        "  needed a human slipped through.",
        "- Review-queue precision shows whether adjusters see claims that",
        "  genuinely need them, or clean claims the rules were too strict on.",
        "- Routing thresholds (confidence, amount limit) are the tuning",
        "  knobs; the harness makes their trade-off measurable.",
        "",
        "## Limitations",
        "",
        "- Synthetic claims with template descriptions; real submissions",
        "  are longer, messier, and include attachments to actually read.",
        "- Naive Bayes baseline; a transformer classifier is the v2 swap.",
        "- No fraud detection, coverage verification, or payment logic —",
        "  triage only, by design.",
    ]
    path = out / "evaluation.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    m = run_evaluation()
    p = write_report(m)
    print(json.dumps(m, indent=2))
    print(f"\nReport written to {p}")
