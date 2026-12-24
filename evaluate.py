"""Report retrieval and abstention metrics for the versioned question set."""

import argparse
import json
from pathlib import Path

from retrieval import HandbookIndex


def evaluate(index, cases):
    answerable = [case for case in cases if case[1]]
    unsupported = [case for case in cases if not case[1]]
    report = {"answerable": len(answerable), "unsupported": len(unsupported)}
    for mode in ("word", "hybrid"):
        ranks = []
        for question, target in answerable:
            retrieved = index.search(question, hybrid=(mode == "hybrid"))
            references = [passage.reference.removeprefix("handbook/") for passage, _ in retrieved]
            ranks.append(references.index(target) + 1 if target in references else 0)
        report[mode] = {
            "recall_at_1": round(sum(rank == 1 for rank in ranks) / len(ranks), 4),
            "recall_at_3": round(sum(rank > 0 for rank in ranks) / len(ranks), 4),
            "mrr_at_3": round(sum(1 / rank for rank in ranks if rank) / len(ranks), 4),
        }
    correct = 0
    failures = []
    for question, expected in cases:
        answer = index.answer(question)
        actual = (
            answer["citations"][0]["reference"].removeprefix("handbook/")
            if answer["citations"]
            else None
        )
        if expected == actual:
            correct += 1
        else:
            failures.append({"question": question, "expected": expected, "actual": actual})
    report["correct_answer_or_abstain"] = round(correct / len(cases), 4)
    report["unsupported_abstention_rate"] = round(
        sum(index.answer(query)["status"] == "insufficient_evidence" for query, _ in unsupported)
        / len(unsupported),
        4,
    )
    report["failures"] = failures
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("artifacts/evaluation.json"))
    args = parser.parse_args()
    cases = json.loads(Path("examples/questions.json").read_text())
    report = evaluate(HandbookIndex(), cases)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = json.dumps(report, indent=2) + "\n"
    args.output.write_text(result)
    print(result, end="")
