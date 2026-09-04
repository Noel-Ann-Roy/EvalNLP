from app.nlp.scoring import score_answer

rubric = [
    {
        "concept": "key-value mapping via hash function",
        "claim": "A hash table maps keys to array indices using a hash function.",
        "weight": 0.5,
    },
    {
        "concept": "collision handling",
        "claim": "Hash collisions are handled using chaining or open addressing.",
        "weight": 0.5,
    },
]

print("--- CORRECT ANSWER ---")
correct_answer = (
    "A hash table stores data using a hash function that maps keys to array indices. "
    "When two keys hash to the same index, that's called a collision, "
    "which can be handled using chaining or open addressing."
)
result = score_answer(correct_answer, rubric)
print("Score:", result["score"])
for line in result["feedback"]:
    print(" ", line)

print("\n--- WRONG ANSWER (contradicts collision handling) ---")
wrong_answer = (
    "A hash table stores data using a hash function that maps keys to array indices. "
    "Hash tables never have collisions because every key always gets a unique index."
)
result = score_answer(wrong_answer, rubric)
print("Score:", result["score"])
for line in result["feedback"]:
    print(" ", line)

print("\n--- INCOMPLETE ANSWER (omits collision handling entirely) ---")
incomplete_answer = (
    "A hash table stores data using a hash function that maps keys to array indices."
)
result = score_answer(incomplete_answer, rubric)
print("Score:", result["score"])
for line in result["feedback"]:
    print(" ", line)