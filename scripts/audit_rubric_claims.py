"""
Systematically audits every rubric claim in the seed question bank for the
compound-clause NLI weakness found in the Stack vs Queue bug: a claim that
bundles a main fact with a restated elaboration (e.g. "X does A, doing B")
can fail to be entailed by an answer that only restates the main fact.

For each rubric claim, we generate a natural "main-fact-only" paraphrase by
truncating at the first comma-introduced relative/gerund clause, then check
whether the model correctly entails it. A claim without a comma is skipped
(nothing to truncate, so the risk pattern doesn't apply).
"""
import re
from app.nlp.verification import verify_claim
from scripts.seed_data import QUESTIONS

# Patterns that introduce a restating/elaborating clause after a comma -
# this is the structural signature of the bug we found.
RISK_PATTERN = re.compile(
    r",\s*(where|which|removing|meaning|since|because|resolving|storing|allowing|ensuring)",
    flags=re.IGNORECASE,
)


def find_flagged_claims():
    flagged = []
    for q in QUESTIONS:
        if not q.get("rubric"):
            continue
        for item in q["rubric"]:
            claim = item["claim"]
            if RISK_PATTERN.search(claim):
                flagged.append((q["title"], item["concept"], claim))
    return flagged


def make_main_clause_only(claim: str) -> str:
    """Truncate at the first comma that introduces a risky elaboration clause."""
    match = RISK_PATTERN.search(claim)
    return claim[: match.start()].strip() + "."


def audit():
    flagged = find_flagged_claims()
    print(f"Found {len(flagged)} rubric claims matching the risk pattern.\n")

    failures = []
    for question_title, concept, claim in flagged:
        main_clause_answer = make_main_clause_only(claim)
        result = verify_claim(premise=main_clause_answer, hypothesis=claim)

        status = "OK" if result["label"] == "entailment" else "RISK"
        if status == "RISK":
            failures.append((question_title, concept, claim, main_clause_answer, result))

        print(f"[{status}] {question_title} :: {concept}")
        print(f"    claim:        {claim}")
        print(f"    test answer:  {main_clause_answer}")
        print(f"    NLI result:   {result['label']} (entailment={result['scores']['entailment']:.3f})")
        print()

    print(f"\n=== Summary: {len(failures)} / {len(flagged)} flagged claims actually fail this test ===")
    for title, concept, claim, answer, result in failures:
        print(f"- {title} :: {concept}")

    return failures


if __name__ == "__main__":
    audit()