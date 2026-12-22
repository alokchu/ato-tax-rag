# ATO Tax RAG Assistant

A portfolio project that answers questions from public Australian Taxation Office guidance and points to the passages it used. This is a learning prototype, not tax advice.

## Week 1: first cited answer

Start with local keyword retrieval over five saved ATO pages, then optionally send just three matching passages and one fixed question to Gemini on Vertex AI. This first test does **not** use embeddings or FAISS. The vector pipeline in `src/embed.py` and `src/ask.py` is an older scaffold that still needs to move to the supported SDK; don't run those scripts yet.

### Try retrieval first (free, no cloud account needed)

Use Python 3.10+ and Git. From a new folder on your Mac:

```sh
git clone --branch staging --single-branch https://github.com/alokchu/ato-tax-rag.git
cd ato-tax-rag
python3 src/chunk.py
python3 src/vertex_smoke.py
```

You should see three source passages, not a generated answer. The test asks for the lower **2025–26 Medicare levy threshold for a single taxpayer not entitled to SAPTO**. In the retrieved ATO table, the expected figure is **A$28,011**.

### Optional: make one paid Vertex AI request

First confirm `ato-tax-rag` is the only project linked to its separate billing account and the saved spend cap covers Vertex AI on that project. A Vertex spend cap can take time to kick in and does not cap unrelated services. Verify the Vertex AI API is enabled for this project and your account has permission to call it and use its quota. Do not change the Hairhouse project.

In Terminal run `gcloud --version`. If it is not installed, see the [Google Cloud CLI setup guide](https://docs.cloud.google.com/sdk/docs/install-sdk). Then use a fresh Terminal session and the isolated configuration below so you don't overwrite any existing Cloud CLI setup. Sign in only with the account that owns `ato-tax-rag`. CLI sign-in and application-default login are separate.

```sh
export CLOUDSDK_CONFIG="$HOME/.config/gcloud-ato-tax-rag"
gcloud config set project ato-tax-rag && \
  gcloud auth login && \
  gcloud auth application-default login && \
  gcloud auth application-default set-quota-project ato-tax-rag
```

Stop if any line fails; do not share credentials or token output. Once setup is verified, run these from the cloned repo in the same Terminal session:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'google-genai==2.33.0'
python src/vertex_smoke.py --run-vertex
```

The last command makes one billable text generation request to `gemini-3.1-flash-lite` on the global endpoint, with one candidate, up to 512 output tokens and no automatic retries. It sends only the fixed question and three public ATO passages. For scale, 2,000 input and 512 output tokens would cost about US$0.0013 at the [published standard global rates](https://cloud.google.com/vertex-ai/generative-ai/pricing), before currency conversion and tax. This is an estimate. Compare the generated number, income year and cited passage against the ATO table; a valid citation marker doesn't prove the claim.

## What's next

- Migrate the vector scaffold to the Google Gen AI SDK, embed the ATO chunks and retrieve them with a local FAISS index.
- Test known questions and check citations against the source passages.
- Add checks for unsupported answers, human approval for draft actions, an API gateway and call logs.

See [data/SOURCES.md](data/SOURCES.md) for the seed corpus and source links.
