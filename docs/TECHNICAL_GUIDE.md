# Technical Guide — Insurance Claims Document Triage

*Engineering deep-dive. Short version: [ABSTRACT_OVERVIEW.md](ABSTRACT_OVERVIEW.md).
Diagrams: [ARCHITECTURE.md](ARCHITECTURE.md).*

## 1. Why triage is the right first automation

Claims organizations automate intake first because it is high-volume,
rule-heavy, and reversible: a misrouted claim can be re-queued,
while a wrong payment cannot be un-sent. The design goal is not
maximum automation; it is maximum automation *subject to* nothing
unsafe slipping through. Every metric in this project follows from
that framing.

## 2. Data model

`data.py` generates 200 claims over five types with template
descriptions, Saskatchewan cities, and per-type required documents:

| Type | Required documents |
|---|---|
| auto_collision | police report, photos, repair estimate |
| auto_glass | photos, repair estimate |
| property_water | photos, plumber invoice |
| property_theft | police report, item list |
| liability | incident statement, medical bills |

Messiness is injected deliberately: ~25% of claims miss a document,
~8% each miss policy number, date, or amount. Ground truth keeps the
true type, fields, and completeness so every stage can be scored.

## 3. Classification

Multinomial Naive Bayes over word counts (`classify.py`), trained on
120 claims, tested on 80. Accuracy 100% on template descriptions —
expected, and not the interesting number. What matters for routing
is the posterior confidence: claims below 0.80 confidence go to a
human even if everything else looks clean. Naive Bayes posteriors
are notoriously overconfident; on real data I would calibrate
(Platt/isotonic) or move to a transformer with temperature scaling.
The interface — type plus confidence — stays the same.

## 4. Extraction and completeness

Regex extraction of policy number, ISO date, and amount; document
detection against the known document vocabulary (`triage.py`).
Completeness compares attached documents with the predicted type's
requirements. Note the dependency: if classification is wrong, the
completeness check applies the wrong rule set — one more reason
low-confidence claims never auto-process.

## 5. Routing policy

Straight-through requires all of: no missing documents, no missing
fields, confidence ≥ 0.80, amount ≤ $5,000. Any failure routes to
human review with machine-readable reasons. The thresholds are named
constants, not buried literals, because they are business policy and
will be tuned per claim segment in production.

## 6. Results

| Metric | Value |
|---|---|
| Classification accuracy | 100% |
| Field extraction accuracy | 100% |
| Straight-through rate | 26% |
| Unsafe automations | 0 |
| Human review rate | 74% |
| Review-queue precision | 100% |
| Latency | 0.056 ms/claim |

Interpretation: with ~25% of claims missing documents and amounts
often above the limit, 26% STP is what the policy allows, not a
model limitation. The tuning study that matters — STP rate versus
unsafe automations as thresholds move — is the natural next
experiment, and the harness supports it directly. Review-queue
precision at 100% means adjusters never see a claim that could have
automated; in production that number drops first and tells you the
rules are too strict.

## 7. Limitations and next steps

- Template descriptions make classification trivial; real narratives
  overlap between types (theft from a vehicle vs auto claim).
- Attachments are names in text, not documents actually read. OCR and
  vision checks on photos/estimates are the real intake problem.
- No coverage verification, fraud signals, or payment logic — triage
  scope only, deliberately.
- Next: transformer classifier with calibrated confidence, attachment
  reading, threshold trade-off curves, adjuster feedback as labels.

## 8. Running it

```bash
PYTHONPATH=src python -m claims_triage.cli
PYTHONPATH=src python -m claims_triage.evaluate
PYTHONPATH=src python -m unittest discover tests -v
```

Standard library only, Python 3.10+.
