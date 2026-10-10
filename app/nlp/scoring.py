from app.nlp.segmentation import segment_into_sentences
from app.nlp.alignment import align_sentences_to_concepts
from app.nlp.verification import verify_claim

# Contradictions hurt more than missing a concept entirely -
# this is the core design principle from the project spec.
CONTRADICTION_PENALTY = -0.5
ENTAILMENT_SCORE = 1.0
NEUTRAL_OR_OMITTED_SCORE = 0.0

# Below this NLI contradiction probability, we don't treat it as a real
# contradiction even if it's not the top label - avoids over-penalizing
# borderline/uncertain cases.
CONTRADICTION_CONFIDENCE_THRESHOLD = 0.5

def score_answer(answer_text: str, rubric: list[dict]) -> dict:
    """
    rubric: list of {"concept": str, "claim": str, "weight": float}
    Returns a full scoring breakdown with per-concept status and feedback.
    """
    sentences = segment_into_sentences(answer_text)
    claims = [item["claim"] for item in rubric]

    aligned = align_sentences_to_concepts(sentences, claims)

    # Group aligned sentences by which claim they matched
    sentences_by_claim = {claim: [] for claim in claims}

    for item in aligned:
        if item["concept"] is not None:
            sentences_by_claim[item["concept"]].append(item["sentence"])

    concept_results = []
    total_score = 0.0

    for rubric_item in rubric:
        claim = rubric_item["claim"]
        weight = rubric_item["weight"]
        matched_sentences = sentences_by_claim[claim]

        # ---------------------------------------------------------
        # No evidence for this concept
        # ---------------------------------------------------------
        if not matched_sentences:
            concept_results.append({
                "concept": rubric_item["concept"],
                "status": "omitted",
                "matched_sentence": None,
                "nli": None,
            })

            total_score += weight * NEUTRAL_OR_OMITTED_SCORE
            continue

        # ---------------------------------------------------------
        # Combine all sentences that support this concept.
        #
        # A concept can be explained across multiple sentences.
        # Therefore, NLI should see the complete evidence rather
        # than evaluating each sentence independently.
        # ---------------------------------------------------------
        combined_evidence = " ".join(matched_sentences)

        nli_result = verify_claim(
            premise=combined_evidence,
            hypothesis=claim,
        )

        # ---------------------------------------------------------
        # Determine the concept status
        # ---------------------------------------------------------
        if (
            nli_result["label"] == "contradiction"
            and nli_result["scores"]["contradiction"]
            >= CONTRADICTION_CONFIDENCE_THRESHOLD
        ):
            status = "contradicted"
            concept_score = CONTRADICTION_PENALTY

        elif nli_result["label"] == "entailment":
            status = "entailed"
            concept_score = ENTAILMENT_SCORE

        else:
            status = "neutral"
            concept_score = NEUTRAL_OR_OMITTED_SCORE

        total_score += weight * concept_score

        concept_results.append({
            "concept": rubric_item["concept"],
            "status": status,
            "matched_sentence": combined_evidence,
            "nli": nli_result,
        })

    # Clamp final score between 0 and 1
    final_score = max(0.0, min(1.0, total_score))

    feedback = _generate_feedback(concept_results)

    return {
        "score": round(final_score, 4),
        "concept_results": concept_results,
        "feedback": feedback,
    }

def _generate_feedback(concept_results: list[dict]) -> list[str]:
    """Template-based feedback - no LLM generation, to avoid hallucination."""
    feedback = []

    for result in concept_results:
        concept = result["concept"]

        if result["status"] == "entailed":
            feedback.append(
                f"✔ Correctly addressed: {concept}"
            )

        elif result["status"] == "contradicted":
            feedback.append(
                f"✘ Contradicted / factually incorrect on: {concept}"
            )

        elif result["status"] == "omitted":
            feedback.append(
                f"— Missing: {concept} (not mentioned in your answer)"
            )

        else:  # neutral
            feedback.append(
                f"? Unclear / insufficient detail on: {concept}"
            )

    return feedback