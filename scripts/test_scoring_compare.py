from app.nlp.scoring_compare import score_compare_answer

rubric = [
    {"concept": "TCP reliability", "claim": "TCP guarantees reliable, ordered delivery of data.",
     "weight": 0.5, "side": "TCP"},
    {"concept": "UDP speed/no guarantee", "claim": "UDP is a fast, connectionless protocol with no delivery guarantees.",
     "weight": 0.5, "side": "UDP"},
]

print("--- BALANCED, CORRECT ANSWER (with contrast language) ---")
answer = (
    "TCP guarantees reliable, ordered delivery of data, whereas UDP is a fast, "
    "connectionless protocol that provides no delivery guarantees."
)
result = score_compare_answer(answer, rubric)
print("Score:", result["score"], "| Per-side:", result["per_side_scores"])
for line in result["feedback"]:
    print(" ", line)

print("\n--- ONE-SIDED ANSWER (strong on TCP, says nothing about UDP) ---")
answer = "TCP guarantees reliable, ordered delivery of data between two hosts."
result = score_compare_answer(answer, rubric)
print("Score:", result["score"], "| Per-side:", result["per_side_scores"])
for line in result["feedback"]:
    print(" ", line)

print("\n--- WRONG ON ONE SIDE (contradicts UDP facts) ---")
answer = (
    "TCP guarantees reliable, ordered delivery of data. "
    "UDP also guarantees reliable delivery just like TCP does."
)
result = score_compare_answer(answer, rubric)
print("Score:", result["score"], "| Per-side:", result["per_side_scores"])
for line in result["feedback"]:
    print(" ", line)