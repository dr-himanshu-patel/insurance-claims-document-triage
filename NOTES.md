# Dev notes

## 2026-12-10
- Framing: automation rate without the unsafe-automation count is
  marketing. The report pairs them everywhere.
- STP rate 26% is policy-bound, not model-bound: missing documents
  and the $5,000 limit do most of the routing. That is realistic.
- Completeness depends on predicted type, so a classification error
  applies the wrong document rules. Confidence gate exists partly
  for this reason.
- Naive Bayes posteriors are overconfident; noted calibration as v2
  work instead of pretending 0.97 means 97%.
- Reasons attached to every review routing. Adjusters should never
  have to guess why a claim landed in their queue.
- TODO: transformer classifier + calibration, attachment OCR/vision,
  threshold trade-off curves, adjuster feedback loop.
