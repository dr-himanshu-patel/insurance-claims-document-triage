"""Synthetic insurance claims with known type, fields, and completeness.

Modelled on a Saskatchewan-style auto/property insurer's intake queue
(public information only; all claims invented here). Each claim is a
free-text submission; some are missing required documents or fields,
the way real intake queues look.

Ground truth records the claim type, structured fields, and whether
the submission is complete — so classification, extraction, and the
straight-through vs human-review routing can all be scored.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

CLAIM_TYPES = ["auto_collision", "auto_glass", "property_water",
               "property_theft", "liability"]
DESCRIPTIONS = {
    "auto_collision": [
        "rear-ended at a traffic light, bumper and trunk damaged",
        "slid on ice into another vehicle at an intersection",
        "hit a deer on the highway, front end damage",
        "backed into a parked truck in a parking lot",
    ],
    "auto_glass": [
        "rock chip spread into a crack across the windshield",
        "windshield cracked by gravel on the highway",
        "side window shattered, glass replacement needed",
    ],
    "property_water": [
        "burst pipe flooded the basement overnight",
        "water heater leaked and damaged the flooring",
        "sewer backup damaged carpets and drywall",
    ],
    "property_theft": [
        "garage broken into, tools and bicycle stolen",
        "vehicle broken into, laptop and bag taken",
        "shed lock cut, snow blower missing",
    ],
    "liability": [
        "visitor slipped on icy steps and injured a wrist",
        "dog bit a neighbour, medical bills submitted",
        "tree fell on neighbour fence during a storm",
    ],
}
CITIES = ["Saskatoon", "Regina", "Prince Albert", "Moose Jaw", "Yorkton"]
REQUIRED_DOCS = {
    "auto_collision": ["police_report", "photos", "repair_estimate"],
    "auto_glass": ["photos", "repair_estimate"],
    "property_water": ["photos", "plumber_invoice"],
    "property_theft": ["police_report", "item_list"],
    "liability": ["incident_statement", "medical_bills"],
}
ALL_DOCS = sorted({d for docs in REQUIRED_DOCS.values() for d in docs})


@dataclass
class Claim:
    claim_id: str
    text: str
    claim_type: str
    policy_number: str | None
    incident_date: str | None
    amount: int | None
    city: str
    documents: list[str] = field(default_factory=list)

    @property
    def missing_documents(self) -> list[str]:
        return [d for d in REQUIRED_DOCS[self.claim_type]
                if d not in self.documents]

    @property
    def is_complete(self) -> bool:
        return (not self.missing_documents
                and self.policy_number is not None
                and self.incident_date is not None
                and self.amount is not None)


def make_claim(seed: int) -> Claim:
    rng = random.Random(seed)
    claim_type = rng.choice(CLAIM_TYPES)
    description = rng.choice(DESCRIPTIONS[claim_type])
    city = rng.choice(CITIES)
    policy = f"SK-{rng.randint(100000, 999999)}"
    date = f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
    amount = rng.choice([450, 900, 1800, 3500, 7500, 15000, 40000])
    documents = list(REQUIRED_DOCS[claim_type])

    # Real intake is messy: sometimes documents or fields are missing.
    roll = rng.random()
    if roll < 0.25 and documents:
        documents.remove(rng.choice(documents))
    policy_field = None if rng.random() < 0.08 else policy
    date_field = None if rng.random() < 0.08 else date
    amount_field = None if rng.random() < 0.08 else amount

    parts = [f"Claim submission from {city}. Incident: {description}."]
    if policy_field:
        parts.append(f"Policy number {policy_field}.")
    if date_field:
        parts.append(f"Date of incident {date_field}.")
    if amount_field:
        parts.append(f"Estimated amount ${amount_field:,}.")
    if documents:
        parts.append("Attached documents: " + ", ".join(documents) + ".")
    return Claim(claim_id=f"claim-{seed}", text=" ".join(parts),
                 claim_type=claim_type, policy_number=policy_field,
                 incident_date=date_field, amount=amount_field,
                 city=city, documents=documents)


def make_corpus(n: int = 200, seed_base: int = 9000) -> list[Claim]:
    return [make_claim(seed_base + i) for i in range(n)]
