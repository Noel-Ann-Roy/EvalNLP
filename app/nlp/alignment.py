from sentence_transformers import SentenceTransformer, util

_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def align_sentences_to_concepts(
    sentences: list[str],
    concepts: list[str],
    min_similarity: float = 0.35,
) -> list[dict]:
    """
    For each candidate sentence, find the rubric concept it's most semantically
    similar to. If the best match is below min_similarity, treat it as unaligned
    (the sentence doesn't clearly address any rubric concept).

    Returns a list of dicts:
    [{"sentence": str, "concept": str | None, "similarity": float}, ...]
    """
    if not sentences or not concepts:
        return []

    sentence_embeddings = _model.encode(sentences, convert_to_tensor=True)
    concept_embeddings = _model.encode(concepts, convert_to_tensor=True)

    similarity_matrix = util.cos_sim(sentence_embeddings, concept_embeddings)

    results = []
    for i, sentence in enumerate(sentences):
        scores = similarity_matrix[i]
        best_idx = int(scores.argmax())
        best_score = float(scores[best_idx])

        results.append({
            "sentence": sentence,
            "concept": concepts[best_idx] if best_score >= min_similarity else None,
            "similarity": round(best_score, 4),
        })

    return results