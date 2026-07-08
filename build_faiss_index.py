import faiss
import numpy as np

EMBEDDINGS_FILE = "outputs/candidate_embeddings.npy"
INDEX_FILE = "outputs/candidate_index.faiss"

print("Loading embeddings...")

embeddings = np.load(EMBEDDINGS_FILE).astype("float32")

print("Embedding Shape:", embeddings.shape)

# Normalize for cosine similarity
faiss.normalize_L2(embeddings)

dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(embeddings)

faiss.write_index(index, INDEX_FILE)

print("\nDone!")

print("Vectors Indexed:", index.ntotal)