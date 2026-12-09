# ATO Tax RAG Assistant

A question-answering assistant over Australian Taxation Office guidance. Ask a
tax question in plain English; it retrieves the relevant ATO passages and
answers **with citations to the exact source section and URL**.

This is a portfolio project, built in public over 4 weeks.

## What it proves

- **RAG done properly**: chunking, embeddings, vector search (FAISS), and
  grounded answers that quote their sources instead of hallucinating.
- **Prompt engineering**: a system prompt that forces citation and refuses to
  guess when the sources don't cover the question.
- **Production habits** (weeks 3-4): prompt-injection defences, a human
  approval step before anything leaves the system, an API gateway with auth
  and rate limits, and call logging/observability.

## How it works

```
data/*.md  -->  src/chunk.py  -->  src/embed.py  -->  src/ask.py
 ATO pages      chunks.jsonl      index.faiss       question in,
                                 (Vertex AI         cited answer out
                                  embeddings)
```

1. `src/collect.py` - downloads the source pages listed in `data/SOURCES.md`.
2. `src/chunk.py` - splits the markdown into overlapping passages, keeping the
   source URL and section heading on every chunk (`data/chunks.jsonl`).
3. `src/embed.py` - embeds every chunk with Vertex AI and builds a local FAISS
   index (`data/index.faiss`).
4. `src/ask.py` - embeds your question, retrieves the top chunks, and asks
   Gemini (Vertex AI) to answer using only those chunks, with citations.

## Setup

You need a GCP project with Vertex AI enabled and a budget alert set (see
`data/SOURCES.md` for the source list; billing notes below).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your GCP project id
gcloud auth application-default login
```

## Run

```bash
python src/collect.py   # refresh the source pages (optional, data/ is committed)
python src/chunk.py     # data/*.md -> data/chunks.jsonl
python src/embed.py     # chunks.jsonl -> data/index.faiss (calls Vertex AI)
python src/ask.py "Do I pay the Medicare levy if I earn $30,000?"
```

## Cost guardrails

- A **A$20 budget alert** on the GCP project is step zero; nothing runs without it.
- Embeddings for the seed corpus are a one-off few-thousand-token job (cents).
- `ask.py` sends only the top-k chunks, not the whole corpus.

## The 4-week plan

- **Week 1 (this)**: basic RAG with citations + the DeepLearning.AI RAG course.
- **Week 2**: a 25-question test set with known answers; tune chunk size,
  top-k and the prompt until 20/25 pass.
- **Week 3**: guardrails - prompt-injection defences, refusal on out-of-scope
  questions, human approval step, API gateway with auth + rate limits.
- **Week 4**: log every call, small dashboard, demo video, LinkedIn post.

## Disclaimer

Learning project. It summarises public ATO pages and is **not tax advice**.
