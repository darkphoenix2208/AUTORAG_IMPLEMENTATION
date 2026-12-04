"""Score externally supplied held-out questions against configured RAG pipelines."""
from statistics import mean
from time import perf_counter


def compare(cases, configurations):
    """Use identical cases across configurations; each value is (pipeline, query kwargs)."""
    cases = list(cases)
    if not cases or any(not case["expected_sources"] for case in cases):
        raise ValueError("Provide held-out cases with expected document source IDs")
    if len({case["id"] for case in cases}) != len(cases):
        raise ValueError("Case IDs must be unique")

    reports = {}
    for name, (pipeline, query_options) in configurations.items():
        rows = []
        for case in cases:
            started = perf_counter()
            row = {"case_id": case["id"], "hit": False, "reciprocal_rank": 0.0}
            try:
                result = pipeline.query(case["question"], **query_options)
                expected = set(case["expected_sources"])
                for rank, document in enumerate(result["retrieved_docs"], start=1):
                    source = (document.get("metadata") or {}).get("source")
                    if source in expected:
                        row.update(hit=True, reciprocal_rank=1 / rank)
                        break
            except Exception as error:
                row["error_type"] = type(error).__name__
            row["duration_ms"] = round((perf_counter() - started) * 1000, 3)
            rows.append(row)
        reports[name] = {
            "cases": rows,
            "hit_rate": mean(row["hit"] for row in rows),
            "mean_reciprocal_rank": mean(row["reciprocal_rank"] for row in rows),
            "failed_queries": sum("error_type" in row for row in rows),
        }
    return reports
