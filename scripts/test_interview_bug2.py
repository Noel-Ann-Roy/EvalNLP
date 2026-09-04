from app.nlp.verification import verify_claim
from app.nlp.segmentation import segment_into_clauses

answer = "A stack follows Last-In-First-Out order, whereas a queue follows First-In-First-Out order."
clauses = segment_into_clauses(answer)
print("Clauses:", clauses)

queue_claim = "A queue follows First-In-First-Out order, removing the oldest element first."

for clause in clauses:
    result = verify_claim(premise=clause, hypothesis=queue_claim)
    print(f"\nPremise: {clause!r}")
    print(f"Hypothesis: {queue_claim!r}")
    print("Result:", result)