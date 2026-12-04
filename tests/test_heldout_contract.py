from unittest import TestCase

from autorag.heldout import compare


class Pipeline:
    def query(self, question, **options):
        if question == "Unavailable":
            raise RuntimeError("Backend unavailable")
        return {"retrieved_docs": [
            {"metadata": {"source": "other"}},
            {"metadata": {"source": "expected"}},
        ][:options["top_k"]]}


class HeldoutTest(TestCase):
    def test_comparison_uses_source_ids_and_keeps_failed_cases(self):
        cases = [
            {"id": "one", "question": "Question", "expected_sources": ["expected"]},
            {"id": "two", "question": "Unavailable", "expected_sources": ["expected"]},
        ]
        report = compare(cases, {
            "baseline": (Pipeline(), {"top_k": 1}),
            "candidate": (Pipeline(), {"top_k": 2}),
        })
        self.assertEqual(report["baseline"]["hit_rate"], 0.0)
        self.assertEqual(report["candidate"]["hit_rate"], 0.5)
        self.assertEqual(report["candidate"]["mean_reciprocal_rank"], 0.25)
        self.assertEqual(report["candidate"]["failed_queries"], 1)
