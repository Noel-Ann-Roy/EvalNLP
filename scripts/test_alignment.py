from app.nlp.segmentation import segment_into_sentences
from app.nlp.alignment import align_sentences_to_concepts

answer = (
    "A hash table stores data using a hash function. "
    "It maps keys to array indices. "
    "When two keys hash to the same index, that's called a collision. "
    "Collisions can be handled using chaining or open addressing."
)

concepts = [
    "key-value mapping via hash function",
    "collision handling (chaining or open addressing)",
]

sentences = segment_into_sentences(answer)
aligned = align_sentences_to_concepts(sentences, concepts)

for item in aligned:
    print(f"[{item['similarity']}] -> {item['concept']}")
    print(f"   \"{item['sentence']}\"")