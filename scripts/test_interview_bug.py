from app.nlp.scoring_compare import score_compare_answer

rubric = [
    {"concept": "stack is LIFO", "claim": "A stack follows Last-In-First-Out order.", "weight": 0.5, "side": "Stack"},
    {"concept": "queue is FIFO", "claim": "A queue follows First-In-First-Out order.", "weight": 0.5, "side": "Queue"},
]

answer = "A stack follows Last-In-First-Out order, whereas a queue follows First-In-First-Out order."

result = score_compare_answer(answer, rubric)
print("Score:", result["score"])
print("Per-side:", result["per_side_scores"])
for c in result["concept_results"]:
    print(" ", c)