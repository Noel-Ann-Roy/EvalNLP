import json
from pathlib import Path
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from app.nlp.verification import verify_claim

data_path = Path("research/data/test.json")
with open(data_path, "r", encoding="utf-8") as f:
    test_data = json.load(f)

y_true = []
y_pred = []

for i, ex in enumerate(test_data, 1):
    result = verify_claim(premise=ex["premise"], hypothesis=ex["hypothesis"])
    y_true.append(ex["label"])
    y_pred.append(result["label"])
    if i % 50 == 0 or i == len(test_data):
        print(f"Evaluated {i}/{len(test_data)}")

print("\nOverall Accuracy:", round(accuracy_score(y_true, y_pred) * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(y_true, y_pred, digits=4))

labels = ["entailment", "neutral", "contradiction"]
print("Confusion Matrix (rows=true, cols=pred):", labels)
print(confusion_matrix(y_true, y_pred, labels=labels))