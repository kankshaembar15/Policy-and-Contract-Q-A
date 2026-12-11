"""Evaluate scope-refusal and answer citation coverage against 15 questions."""
import argparse
import json
from pathlib import Path

from rag import ABSTAIN, build_rag

DEFAULT_CASES = Path(__file__).resolve().parent / "evaluation" / "questions.json"


def evaluate(rag, cases: list[dict]) -> dict:
    records = []
    for item in cases:
        result = rag.answer(item["question"])
        expected = bool(item["answerable"])
        correct_scope = (not result.abstained) == expected
        has_citation = bool(result.citations) and all(
            citation in result.text for citation in result.citations
        )
        supported_answer = (result.abstained and result.text == ABSTAIN) or has_citation
        records.append({
            "id": item["id"],
            "question": item["question"],
            "expected_answerable": expected,
            "abstained": result.abstained,
            "scope_correct": correct_scope,
            "citations_present": has_citation,
            "output_format_valid": supported_answer,
            "answer": result.text,
        })
    answerable = [r for r in records if r["expected_answerable"]]
    out_of_scope = [r for r in records if not r["expected_answerable"]]
    return {
        "questions": len(records),
        "answerable_questions": len(answerable),
        "out_of_scope_questions": len(out_of_scope),
        "correct_scope_count": sum(r["scope_correct"] for r in records),
        "correct_scope_rate": sum(r["scope_correct"] for r in records) / max(1, len(records)),
        "declined_out_of_scope": sum(r["abstained"] for r in out_of_scope),
        "total_out_of_scope": len(out_of_scope),
        "answered_in_scope": sum(not r["abstained"] for r in answerable),
        "total_in_scope": len(answerable),
        "citation_coverage": sum(r["citations_present"] for r in records if not r["abstained"])
            / max(1, sum(not r["abstained"] for r in records)),
        "format_valid_count": sum(r["output_format_valid"] for r in records),
        "records": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", default="data/sample_docs")
    parser.add_argument("--questions", default=str(DEFAULT_CASES))
    parser.add_argument("--report", default="evaluation/results.json")
    parser.add_argument("--threshold", type=float, default=0.30)
    args = parser.parse_args()
    items = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    report = evaluate(build_rag(args.docs, threshold=args.threshold), items)
    target = Path(args.report)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    summary = {key: value for key, value in report.items() if key != "records"}
    print(json.dumps(summary, indent=2))
    print(f"Full per-question report: {target}")


if __name__ == "__main__":
    main()
