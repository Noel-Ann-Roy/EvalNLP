import spacy
import re

_nlp = spacy.load("en_core_web_sm")


def segment_into_sentences(text: str) -> list[str]:
    """Split a candidate's answer into clean, non-empty sentences."""
    doc = _nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents]
    return [s for s in sentences if s]


_CONTRAST_SPLIT_PATTERN = re.compile(
    r"\s*,?\s*\b(whereas|while|however|on the other hand|in contrast|unlike|but)\b\s*",
    flags=re.IGNORECASE,
)


def segment_into_clauses(text: str) -> list[str]:
    """
    Like segment_into_sentences, but also splits compound sentences on
    contrast conjunctions (e.g. "X, whereas Y") into separate clauses.

    Needed for compare/contrast questions, where a single grammatical
    sentence often expresses two distinct, separately-verifiable claims.
    """
    sentences = segment_into_sentences(text)

    clauses = []

    for sentence in sentences:
        parts = _CONTRAST_SPLIT_PATTERN.split(sentence)

        # split() with a capturing group also returns the matched separators.
        # Keep only the actual text segments.
        text_parts = [
            p.strip()
            for i, p in enumerate(parts)
            if i % 2 == 0 and p.strip()
        ]

        clauses.extend(text_parts)

    return clauses