import pandas as pd
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import pickle
import torch

# =========================
# CONFIG
# =========================

PRODUCT_DATA_PATH = "F:/personal/project/Project/Data sets/ecommerce_dataset/products.csv"
FAISS_INDEX_PATH = "product_index.faiss"
METADATA_PATH = "product_metadata.pkl"

EMBED_MODEL = "all-MiniLM-L6-v2"
BATCH_SIZE = 64

# =========================
# DEVICE (GPU / CPU)
# =========================

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# =========================
# LOAD PRODUCT DATA
# =========================

print("\nLoading product dataset...")
products = pd.read_csv(PRODUCT_DATA_PATH)

# =========================
# CREATE PRODUCT TEXT
# =========================

products["description"] = (
    "Product: " + products["product_name"].astype(str) +
    ", Category: " + products["category"].astype(str) +
    ", Brand: " + products["brand"].astype(str) +
    ", Price: " + products["price"].astype(str)
)

print("Total products:", len(products))

# =========================
# LOAD EMBEDDING MODEL
# =========================

print("\nLoading embedding model...")
model = SentenceTransformer(EMBED_MODEL, device=device)

# =========================
# GENERATE EMBEDDINGS
# =========================

print("\nGenerating embeddings...")

embeddings = model.encode(
    products["description"].tolist(),
    batch_size=BATCH_SIZE,
    show_progress_bar=True,
    convert_to_numpy=True
)

# Convert to float32
embeddings = embeddings.astype("float32")

# Normalize for cosine similarity
faiss.normalize_L2(embeddings)

# =========================
# BUILD FAISS INDEX
# =========================

dimension = embeddings.shape[1]

print("\nBuilding FAISS index...")

index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity

# GPU acceleration (optional)
if faiss.get_num_gpus() > 0:
    print("Using FAISS GPU acceleration")
    res = faiss.StandardGpuResources()
    index = faiss.index_cpu_to_gpu(res, 0, index)

index.add(embeddings)

# Move index back to CPU before saving
if isinstance(index, faiss.IndexPreTransform) or faiss.get_num_gpus() > 0:
    index = faiss.index_gpu_to_cpu(index)

# =========================
# SAVE INDEX
# =========================

print("\nSaving FAISS index...")
faiss.write_index(index, FAISS_INDEX_PATH)

# =========================
# SAVE METADATA
# =========================

print("Saving product metadata...")

with open(METADATA_PATH, "wb") as f:
    pickle.dump(products, f)

print("\nFAISS index built successfully!")
print("Total vectors indexed:", index.ntotal)