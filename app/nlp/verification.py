from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from pathlib import Path

# Path to our fine-tuned, domain-adapted NLI model (see research/ for training details)
_MODEL_PATH = str(Path(__file__).resolve().parents[2] / "models" / "evalnlp_nli_finetuned")

_tokenizer = AutoTokenizer.from_pretrained(_MODEL_PATH)
_model = AutoModelForSequenceClassification.from_pretrained(_MODEL_PATH, attn_implementation="eager")
_model.eval()

# Read label order directly from the model config - never hardcode this.
_ID2LABEL = {k: v.lower() for k, v in _model.config.id2label.items()}


def verify_claim(premise: str, hypothesis: str) -> dict:
    """
    Given a candidate's sentence (premise) and a rubric concept statement
    (hypothesis), classify the relationship as entailment / contradiction / neutral.

    Uses a fine-tuned NLI model, adapted on a synthetic domain-specific dataset
    to improve detection of implicit-knowledge contradictions in technical answers.

    Returns: {"label": str, "scores": {"contradiction": float, "entailment": float, "neutral": float}}
    """
    inputs = _tokenizer(premise, hypothesis, return_tensors="pt", truncation=True)

    with torch.no_grad():
        logits = _model(**inputs).logits

    probs = torch.softmax(logits, dim=1)[0]
    scores = {_ID2LABEL[i]: round(float(probs[i]), 4) for i in range(len(probs))}
    predicted_label = _ID2LABEL[int(probs.argmax())]

    return {"label": predicted_label, "scores": scores}
