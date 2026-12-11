# Abstract Overview — Insurance Claims Document Triage

*For hiring managers and non-specialist readers. Technical detail:
[TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md). Diagrams:
[ARCHITECTURE.md](ARCHITECTURE.md).*

## The problem

Every insurance claim starts as a messy submission: a description,
maybe a policy number, some attached documents, sometimes not the
right ones. Before an adjuster can do useful work, someone has to
classify the claim, pull out the key fields, check nothing required
is missing, and decide whether it can flow straight through or needs
human eyes. Done manually, that triage is slow and inconsistent.
Done carelessly by automation, incomplete or high-value claims slip
through without review — the expensive kind of mistake.

## What I built

The triage layer, end to end, on synthetic claims modelled after a
Saskatchewan auto/property insurer:

1. **Classify** — collision, glass, water damage, theft, or liability,
   with a confidence score.
2. **Extract** — policy number, incident date, amount, and which
   documents were attached.
3. **Check completeness** — each claim type has required documents
   (a theft claim needs a police report; a glass claim does not).
4. **Route with reasons** — straight-through only when the claim is
   complete, confidently classified, and under a $5,000 limit.
   Everything else goes to a human queue with the reasons spelled
   out: "missing documents: medical_bills; amount above limit."

## What the numbers say

On 80 held-out synthetic claims: classification and extraction are
perfect (template data — the honest caveat), **26% of claims process
straight through**, and **zero** claims that needed a human were
automated. Every claim sent to the review queue genuinely needed
review. That pairing — automation rate *and* unsafe-automation
count, reported together — is how triage systems should be judged.
Anyone can raise the automation rate by loosening thresholds; the
safety number tells you what it cost.

## Caveats

Synthetic claims with template descriptions. Real intake includes
handwritten forms, photos, estimates to read, and coverage questions
this project deliberately excludes. It is triage only: no fraud
detection, no payment decisions.

## About the author

I'm Himanshu Patel — PhD in computer vision/ML, instructor in AI &
Data Analytics at Saskatchewan Polytechnic in Saskatoon. Building a
triage system for a Saskatchewan-style insurer is my version of
"reverse-engineer the target company's problem and show the work."
Last in a series of six portfolio projects on evaluation and
guardrails around AI systems.
