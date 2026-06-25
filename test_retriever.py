from src.retriever import fast_filter

keywords = [
    "machine learning",
    "embeddings",
    "faiss",
    "pinecone",
    "llm",
    "nlp",
    "retrieval",
    "ranking"
]

candidates = fast_filter(
    "data/candidates.jsonl",
    keywords
)

print("Shortlisted:", len(candidates))