from app.nlp.verification import verify_claim

# Refined hypotheses: phrased as full, self-contained factual claims,
# closely mirroring how a correct interview answer would actually state them.

# Case 1: correct answer -> should be ENTAILMENT
result1 = verify_claim(
    premise="Hash tables handle collisions using chaining or open addressing.",
    hypothesis="A hash table resolves collisions between keys by using chaining or open addressing.",
)
print("Case 1 (should be entailment):", result1)

# Case 2: WRONG answer, directly denies the rubric claim -> should be CONTRADICTION
result2 = verify_claim(
    premise="Hash tables never have collisions because every key gets a unique index.",
    hypothesis="A hash table resolves collisions between keys by using chaining or open addressing.",
)
print("Case 2 (should be contradiction):", result2)

# Case 2b: even more direct denial, explicitly negating the concept -> should be CONTRADICTION
result2b = verify_claim(
    premise="Hash tables do not need to handle collisions since collisions never occur.",
    hypothesis="A hash table resolves collisions between keys by using chaining or open addressing.",
)
print("Case 2b (should be contradiction):", result2b)

# Case 3: unrelated but same domain -> should be NEUTRAL
result3 = verify_claim(
    premise="Binary search trees store elements in sorted order for fast lookup.",
    hypothesis="A hash table resolves collisions between keys by using chaining or open addressing.",
)
print("Case 3 (should be neutral):", result3)

# Case 4: partially correct, mentions chaining but wrong about open addressing -> interesting edge case
result4 = verify_claim(
    premise="Hash tables handle collisions using chaining, but open addressing is not a valid technique for this.",
    hypothesis="A hash table resolves collisions between keys by using chaining or open addressing.",
)
print("Case 4 (should be contradiction or neutral - partial denial):", result4)