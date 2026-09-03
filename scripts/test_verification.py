from app.nlp.verification import verify_claim

# Case 1: correct answer, should be ENTAILMENT
result1 = verify_claim(
    premise="Hash tables handle collisions using chaining or open addressing.",
    hypothesis="Hash collisions are handled using chaining or open addressing.",
)
print("Case 1 (should be entailment):", result1)

# Case 2: WRONG answer (contradicts the fact), should be CONTRADICTION
result2 = verify_claim(
    premise="Hash tables never have collisions because every key gets a unique index.",
    hypothesis="Hash collisions are handled using chaining or open addressing.",
)
print("Case 2 (should be contradiction):", result2)

# Case 3: unrelated sentence, should be NEUTRAL
result3 = verify_claim(
    premise="Binary search trees are used for ordered data.",
    hypothesis="Hash collisions are handled using chaining or open addressing.",
)
print("Case 3 (should be neutral):", result3)