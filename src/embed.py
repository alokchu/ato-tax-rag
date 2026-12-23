"""Embed every chunk with Vertex AI and build a local FAISS index.

Reads:  data/chunks.jsonl
Writes: data/index.faiss  (vectors; chunk text stays in chunks.jsonl,
        row i of the index = line i of the file)

Cost: the seed corpus is a few thousand tokens, so this is cents. The A$20
budget alert on the GCP project should already be in place before you run it.
"""
import json
import os
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv
from google.cloud import aiplatform
from vertexai.language_models import TextEmbeddingModel

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BATCH_SIZE = 100  # Vertex embeddings accept batches; keep well under limits


def main():
    load_dotenv()
    project = os.environ["GOOGLE_CLOUD_PROJECT"]
    region = os.getenv("GOOGLE_CLOUD_REGION", "australia-southeast1")
    model_name = os.getenv("VERTEX_EMBEDDING_MODEL", "text-embedding-004")
    aiplatform.init(project=project, location=region)
    model = TextEmbeddingModel.from_pretrained(model_name)

    chunks = [json.loads(line) for line in (DATA_DIR / "chunks.jsonl").open()]
    print(f"embedding {len(chunks)} chunks with {model_name}")

    vectors = []
    for i in range(0, len(chunks), BATCH_SIZE):
        batch = [c["text"] for c in chunks[i:i + BATCH_SIZE]]
        vectors.extend(e.values for e in model.get_embeddings(batch))

    mat = np.array(vectors, dtype="float32")
    index = faiss.IndexFlatIP(mat.shape[1])  # cosine sim on normalised vectors
    faiss.normalize_L2(mat)
    index.add(mat)
    faiss.write_index(index, str(DATA_DIR / "index.faiss"))
    print(f"wrote index.faiss with {index.ntotal} vectors, dim {mat.shape[1]}")


if __name__ == "__main__":
    main()
