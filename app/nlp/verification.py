from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

_MODEL_NAME = "MoritzLaurer/deberta-v3-base-mnli-fever-anli"

_tokenizer = AutoTokenizer.from_pretrained(_MODEL_NAME)
_model = AutoModelForSequenceClassification.from_pretrained(_MODEL_NAME)
_model.eval()

# Read label order directly from the model config instead of hardcoding it -
# different checkpoints use different id2label orderings, and this bit us once already.
_ID2LABEL = {k: v.lower() for k, v in _model.config.id2label.items()}


def verify_claim(premise: str, hypothesis: str) -> dict:
    """
    Given a candidate's sentence (premise) and a rubric concept statement
    (hypothesis), classify the relationship as entailment / contradiction / neutral.

    Returns: {"label": str, "scores": {"contradiction": float, "entailment": float, "neutral": float}}
    """
    inputs = _tokenizer(premise, hypothesis, return_tensors="pt", truncation=True)

    with torch.no_grad():
        logits = _model(**inputs).logits

    probs = torch.softmax(logits, dim=1)[0]
    scores = {_ID2LABEL[i]: round(float(probs[i]), 4) for i in range(len(probs))}
    predicted_label = _ID2LABEL[int(probs.argmax())]

    return {"label": predicted_label, "scores": scores}