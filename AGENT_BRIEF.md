# AGENT BRIEF: Versioned Python Documentation Assistant

Read this whole file before writing any code. It is the single source of truth for the project. If something is unclear, ask the user instead of guessing. Never silently change scope.

---

## 1. Context

This is a university capstone for an **AI Engineering** course. The teacher will grade:

- A **GitHub repository** with documented code. **The teacher checks the commit history to see how the project evolved**, so commit small, often, with clear messages (see section 12).
- A **technical report**.
- A **demo + presentation**.

### Mandatory features (all must be present)

1. **Document management**: RAG, metadata management, citations, documentation.
2. **Tool calling / MCP**: an MCP server with at least 2 working tools, demonstrated with a client.
3. **Framework usage**: LangChain and/or LangGraph.
4. **Benchmarking**: evaluate both **retrieval** and **generation**.
5. **Web or mobile interface**.

### Expected by the project description

- Ingestion pipeline with metadata and support for **updates** (re-ingesting changed docs).
- Retrieval evaluated with **Recall@k and MRR**.
- **One fine-tuning experiment** compared against the original baseline.
- **At least 50 evaluation questions**, with results and limitations reported.

---

## 2. Project goal

Build an assistant that helps developers find instructions for the **correct version** of Python.

- **Documentation source:** official Python docs, two versions: **3.9** and **3.12**.
- A user asks a question and chooses a version (or asks for a comparison). The assistant answers **only from that version's docs** and **cites the exact section**.
- The main risk this project must solve: answering with instructions from the wrong version.

Why 3.9 vs 3.12: they are close enough that most pages carry over, but far enough apart to have real differences (for example `match` statements in 3.10, `tomllib` in 3.11, `distutils` removed in 3.12, new typing features, changed or deprecated APIs).

---

## 3. Tech stack (defaults, ask before changing)

- **Language:** Python 3.11+
- **Orchestration:** LangGraph (with LangChain components)
- **Vector store:** Qdrant (local, Docker or in-process). Store dense vectors and keep payload metadata for filtering.
- **Retrieval:** hybrid search = dense embeddings + BM25 (sparse), fused with Reciprocal Rank Fusion (RRF), then optional reranking.
- **Embeddings:** open-source model via `sentence-transformers` (default `BAAI/bge-small-en-v1.5`, small enough to fine-tune on a laptop or free GPU).
- **LLM:** configurable through environment variables (API model or local via Ollama). Never hardcode API keys.
- **MCP server:** official `mcp` Python SDK (FastMCP).
- **Interface:** Streamlit (simplest) or Gradio. Pick one and keep it simple.
- **Evaluation:** custom Recall@k and MRR code; Ragas and/or an LLM-as-judge for generation.
- **Tooling:** `uv` or `pip` with `requirements.txt`, `.env` for secrets, `pytest` for tests.

---

## 4. Repository structure

```
python-docs-assistant/
├── README.md
├── AGENT_BRIEF.md
├── .env.example
├── requirements.txt
├── docker-compose.yml          # Qdrant
├── data/
│   ├── raw/                    # downloaded docs, per version (gitignored if large)
│   ├── processed/              # parsed sections as JSONL
│   └── eval/                   # eval questions, train/test splits
├── scripts/
│   ├── download_docs.py        # reproducible download of both versions
│   ├── ingest.py               # parse, chunk, embed, index
│   └── run_eval.py             # runs retrieval + generation benchmarks
├── src/
│   ├── ingestion/              # parsing, chunking, metadata, update logic
│   ├── retrieval/              # dense, bm25, hybrid, rerank
│   ├── generation/             # prompts, answer + citations
│   ├── graph/                  # LangGraph workflow
│   ├── mcp_server/             # MCP tools
│   ├── evaluation/             # metrics (recall@k, mrr, generation)
│   ├── finetuning/             # fine-tune script + comparison
│   └── app/                    # Streamlit/Gradio UI
├── tests/
├── notebooks/                  # optional exploration
└── report/                     # figures, tables, report drafts
```

---

## 5. Data and ingestion

### 5.1 Getting the data

Write `scripts/download_docs.py` so the data download is **reproducible** (the teacher sees it in the repo). Two acceptable sources:

- **Official downloads:** each version has a downloads page (for example `https://docs.python.org/3.12/download.html`) offering the docs as a plain-text or HTML zip. Check the page for the exact current file name.
- **GitHub source:** `github.com/python/cpython`, folder `Doc/`, reStructuredText files. Use the `3.9` and `3.12` branches.

Prefer plain text or reStructuredText over scraping HTML. Section titles and structure stay cleaner.

Scope control: the full docs are large. Start with a **subset** (for example: the tutorial, the library reference for a chosen set of modules, "What's New" pages, and the HOWTOs) so everything runs fast. Expand only if time allows. Document the chosen subset in the README.

### 5.2 Parsing and chunking

- Split **by section** (use headings), not by fixed character count. Keep code blocks intact inside their chunk.
- If a section is too long, split on subsections or paragraphs with a small overlap, but keep the section title as context.
- Target chunk size: roughly 200-500 tokens. Make it a config value.

### 5.3 Metadata (every chunk must have all of these)

| Field | Example |
|---|---|
| `doc_id` | stable hash of version + file + section path |
| `version` | `"3.9"` or `"3.12"` |
| `source_file` | `library/tomllib.rst` |
| `section_path` | `"tomllib > Examples"` |
| `title` | section heading |
| `url` | link to the official online page and anchor |
| `content_hash` | hash of the chunk text (for update detection) |
| `ingested_at` | timestamp |

### 5.4 Updates

Ingestion must be **idempotent**: re-running it must not create duplicates. Use `content_hash` to detect new, changed and removed chunks. Only re-embed what changed. Write a test for this.

---

## 6. Retrieval

1. **Version filter first:** every search takes a `version` argument and filters on the metadata. This is the core feature. A 3.9 question must never return 3.12 chunks, and the other way round.
2. **Hybrid search:** dense + BM25, merged with RRF.
3. **Optional reranker:** cross-encoder reranking of the top candidates. Make it switchable by config so it can be evaluated with and without.
4. Return chunks **with their metadata** so the generator can cite them.

---

## 7. Generation and citations

- Prompt the LLM to answer **only from the provided chunks**.
- Every claim must carry a citation, for example `[3.12 | library/tomllib.rst | Examples]` plus the URL.
- If the context does not contain the answer, the assistant must say so instead of inventing. This includes "this module does not exist in this version."
- Keep prompts in separate files or constants, not scattered in code.

---

## 8. LangGraph workflow

Build a graph with these nodes (adapt names as needed):

1. **Analyze query:** detect the intent (`lookup`, `compare_versions`, `troubleshoot`) and the version(s) mentioned. If the user gave no version, use the UI selection or ask.
2. **Route:**
   - `lookup` -> search the chosen version.
   - `compare_versions` -> retrieve from both versions and call the compare tool.
   - `troubleshoot` -> call the troubleshooting tool.
3. **Retrieve** (with version filter).
4. **Generate** answer with citations.
5. **Check:** verify every citation points to a retrieved chunk of the right version; if not, regenerate or flag.

Draw the graph and put the diagram in the report.

---

## 9. MCP server

Implement an MCP server exposing these tools (the project requires at least 2 working ones; build all 3):

1. `search_documentation(query: str, version: str, top_k: int = 5)`
   Returns the top chunks with metadata and scores.
2. `compare_versions(topic: str, version_a: str = "3.9", version_b: str = "3.12")`
   Retrieves the relevant sections from both versions and returns what changed (added, removed, changed, deprecated), with citations for each side.
3. `find_troubleshooting_steps(error_or_problem: str, version: str)`
   Searches for relevant docs, HOWTOs and notes for the problem in that version and returns steps with citations.

Requirements:
- Clear tool descriptions and typed parameters.
- Input validation (unknown version returns a helpful error).
- A small **MCP client demo script** (and/or connect to an MCP-capable client) that calls the tools. This is needed for the live demo.

---

## 10. Evaluation (very important for the grade)

### 10.1 Evaluation dataset (at least 50 questions, aim for 60+)

Store as JSONL in `data/eval/`. Each item:

```json
{
  "id": "q001",
  "question": "How do I parse a TOML file?",
  "version": "3.12",
  "type": "lookup | version_specific | removed_or_new | compare | troubleshooting",
  "relevant_doc_ids": ["..."],
  "reference_answer": "short ground-truth answer",
  "notes": "optional"
}
```

Distribution target:
- About 40% simple lookup questions that work the same in both versions.
- About 40-50% **version-sensitive** questions (feature exists only in one version, removed, deprecated, behavior changed). These prove the version logic works.
- A few comparison and troubleshooting questions.

Write questions by hand or semi-automatically with an LLM, but **verify ground truth manually** against the real docs. Do not trust LLM-generated labels blindly.

### 10.2 Retrieval metrics

- **Recall@k** for k = 1, 3, 5, 10 and **MRR**.
- Also report **version accuracy**: percentage of retrieved chunks whose version matches the requested one (should be 100% with filtering; show the result without the filter as an ablation to demonstrate its value).
- Compare configs: dense only, BM25 only, hybrid, hybrid + rerank.

### 10.3 Generation metrics

- Faithfulness / groundedness, answer relevance, answer correctness against the reference (Ragas or LLM-as-judge with a clear rubric).
- **Citation accuracy:** do the cited sections exist and support the claim?
- **Wrong-version rate:** answers that use the wrong version's information.

### 10.4 Reporting

`scripts/run_eval.py` must regenerate all numbers and save results to `data/eval/results/` as JSON/CSV so tables in the report are reproducible. Also record **limitations** and failure examples.

---

## 11. Fine-tuning experiment

Goal: improve retrieval by fine-tuning the **embedding model** and compare it to the baseline.

1. Build training pairs (question, relevant passage) from the docs. Generating synthetic questions per chunk with an LLM is fine.
2. **Split by document, not randomly**, so no test chunk or question leaks into training. The 50+ evaluation questions must stay held-out.
3. Fine-tune with `sentence-transformers` (for example `MultipleNegativesRankingLoss`).
4. Re-index with the tuned model and evaluate with the **same metrics and same questions** as the baseline.
5. Report baseline vs fine-tuned (Recall@k, MRR) honestly, even if the improvement is small or negative. Add a short analysis of why.

Keep it small enough to train on a laptop or free GPU (Colab/Kaggle). Save the script and config in `src/finetuning/`.

---

## 12. Interface

A simple Streamlit/Gradio app with:

- Version selector (3.9, 3.12, or "compare both").
- Chat box.
- Answer display with **clickable citations** (source file, section, link to the official page).
- An expander showing the retrieved chunks and their scores (useful for the demo).

---

## 13. Working rules for the agent

- **Work in phases** (below). Finish and test one phase before starting the next.
- **Commit after every meaningful step** with clear messages, for example `feat: add section-based chunker`, `test: ingestion idempotency`, `docs: add eval methodology`. No giant commits. The teacher reads the history.
- Write **docstrings and a README** as you go: setup, how to run ingestion, the app, the MCP server and the evaluation.
- Keep secrets in `.env`, never in the repo. Provide `.env.example`.
- Add tests for chunking, metadata, update logic, version filtering and metrics.
- Pin dependencies. Set random seeds for experiments.
- Prefer simple, readable code over clever code. The student must be able to explain every part in the presentation.
- When making a design decision (chunk size, model, etc.), note it in `report/decisions.md` with the reason. This feeds the technical report.
- Do not invent facts about Python versions. Verify against the downloaded docs.
- If blocked or if a choice changes scope, stop and ask the user.

---

## 14. Build phases

1. **Setup:** repo, environment, Qdrant via Docker, README skeleton, config.
2. **Data:** `download_docs.py`, choose the subset, parse and chunk, metadata, JSONL output.
3. **Index and retrieval:** embeddings, Qdrant indexing, version filter, BM25, hybrid RRF. Quick manual tests.
4. **Generation:** prompt, answer with citations, "not found" behavior.
5. **LangGraph:** routing, compare flow, citation check.
6. **MCP server:** 3 tools, plus the client demo script.
7. **Interface:** Streamlit/Gradio app.
8. **Evaluation:** write 50+ questions, implement metrics, run baseline configs, ablations.
9. **Fine-tuning:** train, re-evaluate, compare.
10. **Final:** clean README, results tables and figures for the report, architecture diagram, demo script, limitations.

---

## 15. Definition of done

- [ ] Both versions ingested with full metadata; re-ingestion creates no duplicates
- [ ] Version filter works; a wrong-version answer is detectable and measured
- [ ] Hybrid retrieval (and optional rerank) working
- [ ] Answers include verifiable citations; "not found" handled
- [ ] LangGraph workflow in place
- [ ] MCP server with 3 tools + working client demo
- [ ] Web interface working
- [ ] 50+ evaluation questions with verified ground truth
- [ ] Recall@k, MRR, and generation metrics reproducible by one command
- [ ] Fine-tuning experiment with baseline comparison
- [ ] Clean commit history, README, tests, decisions log
- [ ] Material ready for the report and demo (diagrams, tables, limitations)

---

## 16. First task for the agent

Start with **Phase 1 (Setup)** and **Phase 2 (Data)** only. When finished, show the repo structure, a sample of 5 processed chunks with metadata, and wait for the user's confirmation before moving to Phase 3.
