"""Field extraction, completeness check, and routing.

Routing policy (the business decision, kept explicit):
- Straight-through processing only when the claim is complete,
  confidently classified, and below the auto-approval amount limit.
- Everything else goes to a human review queue with reasons attached.
Automation rate is meaningless without the error rate on what was
automated, so the evaluation reports both together.
"""
from __future__ import annotations

import re

from .data import ALL_DOCS, REQUIRED_DOCS

AUTO_APPROVE_LIMIT = 5000       # CAD; above this a human always looks
CONFIDENCE_THRESHOLD = 0.80     # classifier posterior needed for STP


def extract_fields(text: str) -> dict:
    policy = re.search(r"Policy number (SK-\d+)", text)
    date = re.search(r"Date of incident (\d{4}-\d{2}-\d{2})", text)
    amount = re.search(r"Estimated amount \$([\d,]+)", text)
    documents = [d for d in ALL_DOCS if d in text]
    return {
        "policy_number": policy.group(1) if policy else None,
        "incident_date": date.group(1) if date else None,
        "amount": int(amount.group(1).replace(",", "")) if amount else None,
        "documents": documents,
    }


def triage(text: str, predicted_type: str, confidence: float) -> dict:
    fields = extract_fields(text)
    missing_docs = [d for d in REQUIRED_DOCS[predicted_type]
                    if d not in fields["documents"]]
    missing_fields = [k for k in ("policy_number", "incident_date", "amount")
                      if fields[k] is None]
    reasons: list[str] = []
    if missing_docs:
        reasons.append(f"missing documents: {', '.join(missing_docs)}")
    if missing_fields:
        reasons.append(f"missing fields: {', '.join(missing_fields)}")
    if confidence < CONFIDENCE_THRESHOLD:
        reasons.append(f"low classification confidence ({confidence:.2f})")
    if fields["amount"] is not None and fields["amount"] > AUTO_APPROVE_LIMIT:
        reasons.append(f"amount ${fields['amount']:,} above auto-approve limit")
    return {
        "predicted_type": predicted_type,
        "confidence": round(confidence, 3),
        "fields": fields,
        "missing_documents": missing_docs,
        "missing_fields": missing_fields,
        "route": "human_review" if reasons else "straight_through",
        "reasons": reasons,
    }
