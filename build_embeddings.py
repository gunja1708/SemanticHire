import json
import numpy as np
from tqdm import tqdm
from sentence_transformers import SentenceTransformer

from src.candidate_parser import candidate_to_text

INPUT_FILE = "data/candidates.jsonl"
MAX_CANDIDATES = 100000

OUTPUT_EMBEDDINGS = "outputs/candidate_embeddings.npy"
OUTPUT_IDS = "outputs/candidate_ids.npy"

# Adjust if needed
READ_BATCH_SIZE = 1000
ENCODE_BATCH_SIZE = 64

model = SentenceTransformer("all-MiniLM-L6-v2")

candidate_ids = []
all_embeddings = []

texts = []

print("Building embeddings...\n")
count = 0

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    for line in tqdm(f):

        if count >= MAX_CANDIDATES:
          break

        count += 1

        candidate = json.loads(line)

        candidate_ids.append(candidate["candidate_id"])

        texts.append(
            candidate_to_text(candidate)
        )

        if len(texts) == READ_BATCH_SIZE:

            embeddings = model.encode(
                texts,
                batch_size=ENCODE_BATCH_SIZE,
                convert_to_numpy=True,
                show_progress_bar=False
            )

            all_embeddings.append(embeddings)

            texts = []

# Encode remaining candidates
if len(texts) > 0:

    embeddings = model.encode(
        texts,
        batch_size=ENCODE_BATCH_SIZE,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    all_embeddings.append(embeddings)

print("\nSaving...")

embeddings = np.vstack(all_embeddings).astype(np.float32)

np.save(
    OUTPUT_EMBEDDINGS,
    embeddings
)

np.save(
    OUTPUT_IDS,
    np.array(candidate_ids)
)

print("\nDone!")

print("Candidates :", len(candidate_ids))
print("Embedding Shape :", embeddings.shape)