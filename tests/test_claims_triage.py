"""Tests: classification, routing safety, completeness logic.

Run: PYTHONPATH=src python -m unittest discover tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from claims_triage import extract_fields, make_corpus, triage
from claims_triage.evaluate import run_evaluation


class TestClaimsTriage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics = run_evaluation()

    def test_classification_is_strong(self):
        self.assertGreaterEqual(self.metrics["classification_accuracy"], 0.9)

    def test_no_unsafe_automations(self):
        # Nothing incomplete or above the limit may slip through.
        self.assertEqual(self.metrics["unsafe_automations"], 0)

    def test_some_claims_go_straight_through(self):
        self.assertGreater(self.metrics["straight_through_rate"], 0)

    def test_incomplete_claim_routes_to_human(self):
        text = ("Claim submission from Saskatoon. Incident: windshield "
                "cracked by gravel on the highway. Policy number SK-123456. "
                "Date of incident 2026-11-02. Estimated amount $900. "
                "Attached documents: photos.")
        result = triage(text, "auto_glass", 0.95)
        self.assertEqual(result["route"], "human_review")
        self.assertIn("repair_estimate", result["missing_documents"])

    def test_field_extraction_round_trip(self):
        claim = make_corpus(1)[0]
        fields = extract_fields(claim.text)
        self.assertEqual(fields["policy_number"], claim.policy_number)
        self.assertEqual(fields["amount"], claim.amount)


if __name__ == "__main__":
    unittest.main()
