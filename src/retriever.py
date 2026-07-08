import faiss
import numpy as np

index = faiss.read_index("outputs/candidate_index.faiss")

candidate_ids = np.load(
    "outputs/candidate_ids.npy",
    allow_pickle=True
)


def retrieve(jd_embedding, top_k=20000):

    query = np.array(
        [jd_embedding],
        dtype=np.float32
    )

    faiss.normalize_L2(query)

    scores, indices = index.search(
        query,
        top_k
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        results.append(
            (
                candidate_ids[idx],
                float(score)
            )
        )

    return results