from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

MODELS = {
    "current (nli-deberta-v3-base)": "cross-encoder/nli-deberta-v3-base",
    "candidate (deberta-v3-base-mnli-fever-anli)": "MoritzLaurer/deberta-v3-base-mnli-fever-anli",
}

CASES = [
    ("Hash tables handle collisions using chaining or open addressing.",
     "A hash table resolves collisions between keys by using chaining or open addressing.",
     "entailment"),
    ("Hash tables never have collisions because every key gets a unique index.",
     "A hash table resolves collisions between keys by using chaining or open addressing.",
     "contradiction"),
    ("Binary search trees store elements in sorted order for fast lookup.",
     "A hash table resolves collisions between keys by using chaining or open addressing.",
     "neutral"),
]

for model_label, model_name in MODELS.items():
    print(f"\n===== {model_label} =====")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    model.eval()

    # different checkpoints use different label orders - read it from config
    id2label = model.config.id2label

    for premise, hypothesis, expected in CASES:
        inputs = tokenizer(premise, hypothesis, return_tensors="pt", truncation=True)
        with torch.no_grad():
            logits = model(**inputs).logits
        probs = torch.softmax(logits, dim=1)[0]
        pred_idx = int(probs.argmax())
        pred_label = id2label[pred_idx].lower()

        mark = "correct" if pred_label.startswith(expected[:5]) else "WRONG"
        print(f"[{mark}] expected={expected} got={pred_label} ({round(float(probs[pred_idx]),3)})")