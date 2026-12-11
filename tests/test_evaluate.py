from types import SimpleNamespace

from evaluate import evaluate
from rag import ABSTAIN


class StubRAG:
    def answer(self, question):
        if "missing" in question:
            return SimpleNamespace(abstained=True, text=ABSTAIN, citations=())
        return SimpleNamespace(
            abstained=False, text="Example [policy.txt, p. 1]",
            citations=("[policy.txt, p. 1]",),
        )


def test_metrics():
    result = evaluate(StubRAG(), [
        {"id": 1, "question": "present", "answerable": True},
        {"id": 2, "question": "missing", "answerable": False},
    ])
    assert result["declined_out_of_scope"] == 1
    assert result["correct_scope_rate"] == 1.0
    assert result["citation_coverage"] == 1.0
