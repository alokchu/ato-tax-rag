"""Ask a question; answer with citations from the ATO source chunks.

Usage:
    python src/ask.py "Do I pay the Medicare levy if I earn $30,000?"

Retrieves the top-k chunks from the FAISS index, then asks Gemini (Vertex AI)
to answer using ONLY those chunks, citing section + URL for every claim.
"""
import json
import os
import sys
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv
from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TOP_K = 5

SYSTEM_PROMPT = """You are a careful assistant answering questions about
Australian tax using ONLY the source passages below.

Rules:
- Answer only from the passages. If they do not cover the question, say so.
- Cite every claim as [section](source_url) right after the sentence.
- Keep it short and plain. This is information, not tax advice - say so.
"""


def retrieve(question: str, embed_model, index, chunks, k=TOP_K):
    q = np.array([embed_model.get_embeddings([question])[0].values], dtype="float32")
    faiss.normalize_L2(q)
    _, ids = index.search(q, k)
    return [chunks[i] for i in ids[0]]


def main():
    question = " ".join(sys.argv[1:]) or input("Question: ")
    load_dotenv()
    aiplatform.init(
        project=os.environ["GOOGLE_CLOUD_PROJECT"],
        location=os.getenv("GOOGLE_CLOUD_REGION", "australia-southeast1"),
    )
    embed_model = TextEmbeddingModel.from_pretrained(
        os.getenv("VERTEX_EMBEDDING_MODEL", "text-embedding-004"))
    gen_model = GenerativeModel(
        os.getenv("VERTEX_GENERATION_MODEL", "gemini-2.0-flash"),
        system_instruction=SYSTEM_PROMPT,
    )

    index = faiss.read_index(str(DATA_DIR / "index.faiss"))
    chunks = [json.loads(line) for line in (DATA_DIR / "chunks.jsonl").open()]

    top = retrieve(question, embed_model, index, chunks)
    context = "\n\n".join(
        f"[{c['section']}]({c['source_url']})\n{c['text']}" for c in top)
    answer = gen_model.generate_content(
        f"Source passages:\n{context}\n\nQuestion: {question}").text

    print(answer)
    print("\n--- sources used ---")
    for c in top:
        print(f"- {c['section']} | {c['source_url']}")


if __name__ == "__main__":
    main()
