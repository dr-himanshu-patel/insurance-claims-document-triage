# Insurance Claims Document Triage

Claims intake is where insurance automation earns its keep: classify
the claim, extract the structured fields, check the submission is
complete, and route it — straight-through for clean low-value claims,
human review for everything else. This project builds that triage
layer, modelled on a Saskatchewan-style auto/property insurer, and
measures automation rate together with automation safety.

> **Read first:** [Abstract Overview](docs/ABSTRACT_OVERVIEW.md) ·
> [Technical Guide](docs/TECHNICAL_GUIDE.md) ·
> [Architecture & Diagrams](docs/ARCHITECTURE.md) ·
> [Evaluation Report](reports/evaluation.md) · [Dev Notes](NOTES.md)

## What it does

- 200 synthetic claims across five types (auto collision, auto glass,
  property water, property theft, liability), with realistic missing
  documents and fields
- **Classification** with a Naive Bayes model and confidence scores
- **Field extraction**: policy number, incident date, amount, attached
  documents
- **Completeness check** against per-type required documents
- **Routing policy**: straight-through only when complete, confidently
  classified, and under a $5,000 auto-approve limit; otherwise human
  review with explicit reasons

## Results

| Metric | Value |
|---|---|
| Classification accuracy | 100% |
| Field extraction accuracy | 100% |
| Straight-through rate | 26% |
| Unsafe automations | 0 |
| Human review rate | 74% |
| Review-queue precision | 100% |

The pairing is the point: 26% of claims automate end to end, and
**zero** claims that needed a human slipped through. Raising the
straight-through rate is easy — loosen the thresholds — so the
evaluation always reports the safety number beside the automation
number. Details in the [evaluation report](reports/evaluation.md).

Caveats: synthetic template claims; real submissions are messier.
Triage only — no fraud detection, coverage checks, or payments.
See [limitations](docs/TECHNICAL_GUIDE.md#7-limitations-and-next-steps).

## Quick start

No third-party packages required (Python 3.10+).

```bash
PYTHONPATH=src python -m claims_triage.cli
PYTHONPATH=src python -m claims_triage.evaluate
PYTHONPATH=src python -m unittest discover tests -v
```

## Repository layout

```
src/claims_triage/
  data.py      Synthetic claims + ground truth + completeness rules
  classify.py  Naive Bayes claim-type classifier with confidence
  triage.py    Field extraction, completeness, routing policy
  evaluate.py  Automation rate + safety evaluation, report
  cli.py       Triage demo with routing reasons
docs/          Abstract overview, technical guide, architecture diagrams
reports/       Generated evaluation report (Markdown + JSON)
tests/         Classification, routing safety, extraction tests
```

## Notes / TODO

- Transformer classifier and attachment reading (photos, estimates).
- Threshold tuning study: STP rate vs unsafe automation trade-off curve.
- Adjuster feedback loop: review outcomes become training labels.

## License

MIT
