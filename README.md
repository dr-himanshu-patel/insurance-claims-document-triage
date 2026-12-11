# Insurance Claims Document Triage

Independent portfolio project by Dr. Himanshu Patel (2026).

## Problem
Insurance claims arrive as unstructured documents that must be classified, extracted, checked for completeness, and routed. This project demonstrates an end-to-end triage system using only public/synthetic data.

## Approach
- Document classification and field extraction
- Completeness and consistency checks with schema validation
- Retrieval over synthetic policy/runbook documents with citations
- Human review queue for low-confidence or high-risk cases

## Evaluation
- Classification accuracy and extraction precision/recall
- Straight-through processing rate in simulation
- Cost and latency per claim
- Failure-mode analysis

## Planned stack
Python, document parsing/OCR, LLM extraction, vector search, FastAPI, Streamlit, Docker

## Status
In development. Built as a target-company style portfolio project; no confidential employer data is used.
