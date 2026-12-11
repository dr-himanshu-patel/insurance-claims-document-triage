# Evaluation Report — Insurance Claims Document Triage

Synthetic claims: 120 train / 80 test, five claim types, realistic missing documents and fields.

| Metric | Value |
|---|---|
| Classification accuracy | 100.0% |
| Field extraction accuracy | 100.0% |
| Straight-through rate | 26.3% |
| Unsafe automations | 0 |
| Human review rate | 73.8% |
| Review-queue precision | 100.0% |
| Latency/claim | 0.056 ms |

## Reading the results

- Straight-through rate is reported together with unsafe
  automations: automating more is only good if nothing that
  needed a human slipped through.
- Review-queue precision shows whether adjusters see claims that
  genuinely need them, or clean claims the rules were too strict on.
- Routing thresholds (confidence, amount limit) are the tuning
  knobs; the harness makes their trade-off measurable.

## Limitations

- Synthetic claims with template descriptions; real submissions
  are longer, messier, and include attachments to actually read.
- Naive Bayes baseline; a transformer classifier is the v2 swap.
- No fraud detection, coverage verification, or payment logic —
  triage only, by design.
