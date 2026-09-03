import spacy

_nlp = spacy.load("en_core_web_sm")


def segment_into_sentences(text: str) -> list[str]:
    """Split a candidate's answer into clean, non-empty sentences."""
    doc = _nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents]
    return [s for s in sentences if s]