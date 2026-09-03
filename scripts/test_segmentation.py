from app.nlp.segmentation import segment_into_sentences

answer = (
    "A hash table stores data using a hash function. "
    "It maps keys to array indices. "
    "When two keys hash to the same index, that's called a collision. "
    "Collisions can be handled using chaining or open addressing."
)

sentences = segment_into_sentences(answer)
for i, s in enumerate(sentences, 1):
    print(f"{i}. {s}")