import faiss
import pickle
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

# =========================
# CONFIG
# =========================

INDEX_PATH = "product_index.faiss"
METADATA_PATH = "product_metadata.pkl"
EMBED_MODEL = "all-MiniLM-L6-v2"

# =========================
# DEVICE
# =========================

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Retriever running on:", device)

# =========================
# LOAD MODEL
# =========================

model = SentenceTransformer(EMBED_MODEL, device=device)

# =========================
# LOAD FAISS INDEX
# =========================

index = faiss.read_index(INDEX_PATH)

# =========================
# LOAD PRODUCT METADATA
# =========================

with open(METADATA_PATH, "rb") as f:
    products = pickle.load(f)

# =========================
# RETRIEVAL FUNCTION
# =========================

def retrieve_product_with_score(query, top_k=3):

    # Generate embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    # Normalize for cosine similarity
    faiss.normalize_L2(query_embedding)

    # Search
    scores, indices = index.search(query_embedding, top_k)

    results = []

    for i, idx in enumerate(indices[0]):

        if idx < 0:
            continue

        product = products.iloc[idx]
        score = float(scores[0][i])

        results.append({
            "product": product,
            "score": score
        })

    return results