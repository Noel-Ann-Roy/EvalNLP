"""
Unit tests for the core NLP pipeline: segmentation, alignment, NLI
verification, and the scoring engines built on top of them.
"""
from app.nlp.segmentation import segment_into_sentences, segment_into_clauses
from app.nlp.alignment import align_sentences_to_concepts
from app.nlp.verification import verify_claim
from app.nlp.scoring import score_answer
from app.nlp.scoring_compare import score_compare_answer


class TestSegmentation:
    def test_splits_multiple_sentences(self):
        text = "A hash table uses a hash function. Collisions are handled via chaining."
        sentences = segment_into_sentences(text)
        assert len(sentences) == 2

    def test_empty_string_returns_empty_list(self):
        assert segment_into_sentences("") == []

    def test_clause_split_on_contrast_conjunction(self):
        text = "TCP is reliable, whereas UDP is not."
        clauses = segment_into_clauses(text)
        assert len(clauses) == 2


class TestAlignment:
    def test_aligns_to_most_similar_concept(self):
        sentences = ["Hash collisions are resolved using chaining."]
        concepts = ["collision handling mechanism", "how keys map to indices"]
        result = align_sentences_to_concepts(sentences, concepts)
        assert result[0]["concept"] == "collision handling mechanism"

    def test_unrelated_sentence_below_threshold_is_unaligned(self):
        sentences = ["The weather today is sunny and warm."]
        concepts = ["hash table collision resolution"]
        result = align_sentences_to_concepts(sentences, concepts, min_similarity=0.5)
        assert result[0]["concept"] is None


class TestNLIVerification:
    def test_entailment_case(self):
        result = verify_claim(
            premise="A man is playing a guitar.",
            hypothesis="A man is playing an instrument.",
        )
        assert result["label"] == "entailment"

    def test_contradiction_case(self):
        result = verify_claim(
            premise="A man is playing a guitar.",
            hypothesis="A man is sleeping.",
        )
        assert result["label"] == "contradiction"

    def test_neutral_case(self):
        result = verify_claim(
            premise="A man is playing a guitar.",
            hypothesis="A man is wearing a red shirt.",
        )
        assert result["label"] == "neutral"

    def test_domain_specific_contradiction_caught_by_finetuned_model(self):
        """Regression test for the core research finding: base NLI models
        miss implicit-knowledge contradictions in technical text, but our
        fine-tuned model correctly catches them."""
        result = verify_claim(
            premise="Hash tables never have collisions because every key gets a unique index.",
            hypothesis="A hash table resolves collisions between keys by using chaining or open addressing.",
        )
        assert result["label"] == "contradiction"

    def test_shortcut_learning_bug_fixed(self):
        """Regression test for the UDP shortcut-learning bug found during
        compare/contrast testing - model previously mislabeled 'no delivery
        guarantees' as contradiction regardless of which protocol it described."""
        result = verify_claim(
            premise="Data sent over UDP is not guaranteed to arrive or be delivered in order.",
            hypothesis="UDP is a fast, connectionless protocol that provides no delivery guarantees.",
        )
        assert result["label"] == "entailment"


class TestDefinitionScoring:
    RUBRIC = [
        {"concept": "hash function mapping", "claim": "A hash table maps keys to array indices using a hash function.", "weight": 0.5},
        {"concept": "collision handling", "claim": "Hash collisions are handled using chaining or open addressing.", "weight": 0.5},
    ]

    def test_fully_correct_answer_scores_high(self):
        answer = (
            "A hash table stores data using a hash function that maps keys to array indices. "
            "Collisions are handled using chaining or open addressing."
        )
        result = score_answer(answer, self.RUBRIC)
        assert result["score"] == 1.0

    def test_contradicted_answer_scores_lower_than_omitted(self):
        wrong = (
            "A hash table stores data using a hash function that maps keys to array indices. "
            "Hash tables never have collisions because every key always gets a unique index."
        )
        incomplete = "A hash table stores data using a hash function that maps keys to array indices."

        wrong_result = score_answer(wrong, self.RUBRIC)
        incomplete_result = score_answer(incomplete, self.RUBRIC)

        assert wrong_result["score"] < incomplete_result["score"]

    def test_omitted_concept_marked_correctly(self):
        answer = "A hash table stores data using a hash function that maps keys to array indices."
        result = score_answer(answer, self.RUBRIC)
        statuses = {c["concept"]: c["status"] for c in result["concept_results"]}
        assert statuses["collision handling"] == "omitted"


class TestCompareScoring:
    RUBRIC = [
        {"concept": "TCP reliability", "claim": "TCP guarantees reliable, ordered delivery of data.", "weight": 0.5, "side": "TCP"},
        {"concept": "UDP speed/no guarantee", "claim": "UDP is a fast, connectionless protocol with no delivery guarantees.", "weight": 0.5, "side": "UDP"},
    ]

    def test_balanced_correct_answer_scores_high(self):
        answer = (
            "TCP guarantees reliable, ordered delivery of data, whereas UDP is a fast, "
            "connectionless protocol that provides no delivery guarantees."
        )
        result = score_compare_answer(answer, self.RUBRIC)
        assert result["score"] == 1.0

    def test_one_sided_answer_bounded_by_weaker_side(self):
        """Core design principle: a strong answer on one side cannot hide a
        completely missing other side behind an average."""
        answer = "TCP guarantees reliable, ordered delivery of data between two hosts."
        result = score_compare_answer(answer, self.RUBRIC)
        assert result["score"] == 0.0
        assert result["per_side_scores"]["TCP"] == 1.0
        assert result["per_side_scores"]["UDP"] == 0.0

    def test_contrast_language_detected(self):
        answer = "TCP is reliable, whereas UDP is not."
        result = score_compare_answer(answer, self.RUBRIC)
        assert result["has_contrast_language"] is True

    def test_contrast_language_absent(self):
        answer = "TCP guarantees reliable ordered delivery."
        result = score_compare_answer(answer, self.RUBRIC)
        assert result["has_contrast_language"] is False

    def test_compound_claim_elaboration_clause_regression(self):
        rubric = [
            {"concept": "stack is LIFO", "claim": "A stack follows Last-In-First-Out order.", "weight": 0.5, "side": "Stack"},
            {"concept": "queue is FIFO", "claim": "A queue follows First-In-First-Out order.", "weight": 0.5, "side": "Queue"},
        ]
        answer = "A stack follows Last-In-First-Out order, whereas a queue follows First-In-First-Out order."
        result = score_compare_answer(answer, rubric)
        assert result["score"] == 1.0
        assert result["per_side_scores"]["Stack"] == 1.0
        assert result["per_side_scores"]["Queue"] == 1.0