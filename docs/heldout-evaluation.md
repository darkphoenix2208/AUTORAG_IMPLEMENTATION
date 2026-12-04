# Held-out retrieval evaluation

Keep questions used by the optimizer separate from the held-out cases. Each held-out
case needs a stable ID, question, and expected original document IDs. Use the same
corpus and cases for baseline and candidate. Index each configuration independently
and pass the initialized pipelines to the comparison.

```python
from autorag.heldout import compare

cases = [{
    "id": "sample-1",
    "question": "Where are refunds documented?",
    "expected_sources": ["payments-guide"],
}]
report = compare(cases, {
    "baseline": (baseline, {"top_k": 3, "temperature": 0}),
    "candidate": (candidate, {"top_k": 5, "temperature": 0}),
})
```

Export case-level results with the experiment configuration. Failed queries count
toward the denominator and are reported separately. This measures retrieval hit
rate and ranking. The optimizer's existing evaluators can assess answer quality
separately against human-authored references.
