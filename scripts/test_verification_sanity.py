from app.nlp.verification import verify_claim

# Classic unambiguous examples to check label mapping correctness

# Should be ENTAILMENT
r1 = verify_claim(
    premise="A man is playing a guitar.",
    hypothesis="A man is playing an instrument.",
)
print("Expected ENTAILMENT:", r1)

# Should be CONTRADICTION
r2 = verify_claim(
    premise="A man is playing a guitar.",
    hypothesis="A man is sleeping.",
)
print("Expected CONTRADICTION:", r2)

# Should be NEUTRAL
r3 = verify_claim(
    premise="A man is playing a guitar.",
    hypothesis="A man is wearing a red shirt.",
)
print("Expected NEUTRAL:", r3)