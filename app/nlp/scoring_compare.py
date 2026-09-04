import re

from app.nlp.segmentation import segment_into_sentences
from app.nlp.alignment import align_sentences_to_concepts
from app.nlp.verification import verify_claim
from app.nlp.segmentation import segment_into_clauses

CONTRADICTION_PENALTY = -0.5
ENTAILMENT_SCORE = 1.0
NEUTRAL_OR_OMITTED_SCORE = 0.0
CONTRADICTION_CONFIDENCE_THRESHOLD = 0.5

# Simple, explainable keyword cues for explicit contrast language.
# Template-based, not ML-based - keeps it deterministic and inspectable,
# consistent with the project's "no hallucination" feedback design.
CONTRAST_MARKERS = [
    "whereas", "while", "on the other hand", "in contrast", "unlike",
    "however", "conversely", "compared to", "as opposed to", "but",
]


def _find_anchored_claim(clause, side_to_claims):
    """
    If a clause mentions one or more side names, anchor it to whichever side's
    name appears EARLIEST in the clause (typically the grammatical subject/topic),
    rather than whichever side happens to be checked first in iteration order.
    """
    matches = []
    for side, side_claims in side_to_claims.items():
        if not side:
            continue
        m = re.search(rf"\b{re.escape(side)}\b", clause, flags=re.IGNORECASE)
        if m:
            matches.append((m.start(), side_claims))

    if not matches:
        return None

    matches.sort(key=lambda x: x[0])
    return matches[0][1]  # side_claims of the earliest-mentioned side


def _score_concepts(answer_text: str, rubric: list[dict]) -> list[dict]:
    clauses = segment_into_clauses(answer_text)
    claims = [item["claim"] for item in rubric]
    aligned = align_sentences_to_concepts(clauses, claims)

    side_to_claims = {}
    for item in rubric:
        side_to_claims.setdefault(item.get("side"), []).append(item["claim"])

    sentences_by_claim = {claim: [] for claim in claims}
    for item in aligned:
        clause = item["sentence"]
        assigned_claim = item["concept"]

        anchored_claims = _find_anchored_claim(clause, side_to_claims)
        if anchored_claims is not None and assigned_claim not in anchored_claims:
            sub_result = align_sentences_to_concepts([clause], anchored_claims, min_similarity=0.0)
            assigned_claim = sub_result[0]["concept"]

        if assigned_claim is not None:
            sentences_by_claim[assigned_claim].append(clause)

    concept_results = []
    for rubric_item in rubric:
        claim = rubric_item["claim"]
        matched_sentences = sentences_by_claim[claim]

        if not matched_sentences:
            concept_results.append({
                "concept": rubric_item["concept"],
                "side": rubric_item.get("side"),
                "weight": rubric_item["weight"],
                "status": "omitted",
                "matched_sentence": None,
                "concept_score": NEUTRAL_OR_OMITTED_SCORE,
            })
            continue

        has_contradiction = False
        has_entailment = False
        best_sentence = matched_sentences[0]

        for sentence in matched_sentences:
            nli_result = verify_claim(premise=sentence, hypothesis=claim)
            if (nli_result["label"] == "contradiction"
                    and nli_result["scores"]["contradiction"] >= CONTRADICTION_CONFIDENCE_THRESHOLD):
                has_contradiction = True
                best_sentence = sentence
            elif nli_result["label"] == "entailment" and not has_contradiction:
                has_entailment = True
                best_sentence = sentence

        if has_contradiction:
            status, concept_score = "contradicted", CONTRADICTION_PENALTY
        elif has_entailment:
            status, concept_score = "entailed", ENTAILMENT_SCORE
        else:
            status, concept_score = "neutral", NEUTRAL_OR_OMITTED_SCORE

        concept_results.append({
            "concept": rubric_item["concept"],
            "side": rubric_item.get("side"),
            "weight": rubric_item["weight"],
            "status": status,
            "matched_sentence": best_sentence,
            "concept_score": concept_score,
        })

    return concept_results


def _detect_contrast_language(answer_text: str) -> bool:
    text_lower = answer_text.lower()
    return any(re.search(rf"\b{re.escape(marker)}\b", text_lower) for marker in CONTRAST_MARKERS)


def score_compare_answer(answer_text: str, rubric: list[dict]) -> dict:
    """
    rubric: list of {"concept": str, "claim": str, "weight": float, "side": "A"|"B"}

    Scoring is bounded by the WEAKER side - a strong answer on side A cannot
    compensate for a weak/contradicted answer on side B. This directly targets
    the failure mode of naive averaging hiding a one-sided answer.
    """
    concept_results = _score_concepts(answer_text, rubric)

    side_scores = {}
    for result in concept_results:
        side = result["side"] or "unspecified"
        side_scores.setdefault(side, {"weighted_sum": 0.0, "weight_total": 0.0})
        side_scores[side]["weighted_sum"] += result["weight"] * result["concept_score"]
        side_scores[side]["weight_total"] += result["weight"]

    per_side_final = {}
    for side, totals in side_scores.items():
        raw = totals["weighted_sum"] / totals["weight_total"] if totals["weight_total"] else 0.0
        per_side_final[side] = max(0.0, min(1.0, raw))

    # The core design rule: final score is bounded by the WEAKER side.
    bounded_score = min(per_side_final.values()) if per_side_final else 0.0

    has_contrast_language = _detect_contrast_language(answer_text)

    feedback = _generate_feedback(concept_results, has_contrast_language)

    return {
        "score": round(bounded_score, 4),
        "per_side_scores": {k: round(v, 4) for k, v in per_side_final.items()},
        "has_contrast_language": has_contrast_language,
        "concept_results": [
            {k: v for k, v in r.items() if k != "concept_score"} for r in concept_results
        ],
        "feedback": feedback,
    }


def _generate_feedback(concept_results: list[dict], has_contrast_language: bool) -> list[str]:
    feedback = []
    for result in concept_results:
        concept = result["concept"]
        side_label = f" [{result['side']}]" if result["side"] else ""
        if result["status"] == "entailed":
            feedback.append(f"✔ Correctly addressed{side_label}: {concept}")
        elif result["status"] == "contradicted":
            feedback.append(f"✘ Contradicted / factually incorrect{side_label}: {concept}")
        elif result["status"] == "omitted":
            feedback.append(f"— Missing{side_label}: {concept} (not mentioned)")
        else:
            feedback.append(f"? Unclear / insufficient detail{side_label}: {concept}")

    if not has_contrast_language:
        feedback.append(
            "— Consider using explicit contrast language (e.g., 'whereas', 'unlike', "
            "'in contrast to') to more clearly draw the comparison."
        )

    return feedback