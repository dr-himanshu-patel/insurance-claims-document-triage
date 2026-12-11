# Architecture — Insurance Claims Document Triage

Diagrams are Mermaid; GitHub renders them natively.

## 1. System block diagram

```mermaid
flowchart TB
    INTAKE["Claim submission<br/>description + documents"]
    CLASSIFY["Classifier<br/>claim type + confidence"]
    EXTRACT["Field extraction<br/>policy, date, amount, documents"]
    CHECK{"Completeness + policy check<br/>required docs, confidence,<br/>amount limit"}
    STP["Straight-through processing<br/>clean, low-value claims"]
    REVIEW["Human review queue<br/>with explicit reasons"]
    EVAL["Evaluation harness<br/>STP rate + unsafe automations"]

    INTAKE --> CLASSIFY
    INTAKE --> EXTRACT
    CLASSIFY --> CHECK
    EXTRACT --> CHECK
    CHECK -->|"complete, confident,<br/>under limit"| STP
    CHECK -->|"anything missing<br/>or high value"| REVIEW
    EVAL -->|"ground-truth comparison"| CHECK
```

## 2. Routing flowchart

```mermaid
flowchart TD
    A["Claim text"] --> B["Classify type<br/>+ confidence"]
    A --> C["Extract fields<br/>+ attached documents"]
    B --> D{"Confidence<br/>>= 0.80?"}
    C --> E{"All required<br/>documents present?"}
    C --> F{"Amount <= $5,000<br/>auto-approve limit?"}
    D -->|"No"| R["Human review<br/>with reasons"]
    E -->|"No"| R
    F -->|"No"| R
    D -->|"Yes"| G{"All checks pass?"}
    E -->|"Yes"| G
    F -->|"Yes"| G
    G -->|"Yes"| S["Straight-through"]
    G -->|"No"| R
```

## 3. Sequence diagram

```mermaid
sequenceDiagram
    participant C as Claimant
    participant T as Triage Service
    participant M as Classifier
    participant A as Adjuster

    C->>T: Submit claim + documents
    T->>M: Classify claim type
    M-->>T: liability (confidence 0.97)
    T->>T: Extract fields, check required documents
    alt complete and under limit
        T-->>C: Claim accepted, processing
    else missing documents or high value
        T->>A: Review queue with reasons
        A-->>C: Request missing documents
    end
```

## 4. Component map

| Component | File | Responsibility |
|---|---|---|
| Data | `src/claims_triage/data.py` | Synthetic claims, required-doc rules |
| Classifier | `src/claims_triage/classify.py` | Naive Bayes type + confidence |
| Triage | `src/claims_triage/triage.py` | Extraction, completeness, routing |
| Evaluation | `src/claims_triage/evaluate.py` | STP rate, safety, report |
| CLI | `src/claims_triage/cli.py` | Routing demo with reasons |
| Tests | `tests/test_claims_triage.py` | Safety and extraction tests |

## 5. Production evolution path

```mermaid
flowchart LR
    V1["v1 (this repo)<br/>synthetic claims<br/>Naive Bayes<br/>rule-based routing"]
    V2["v2<br/>real intake samples<br/>transformer classifier<br/>attachment OCR/vision"]
    V3["v3<br/>adjuster feedback loop<br/>threshold tuning by segment<br/>fraud signals, audit trail"]
    V1 --> V2 --> V3
```
