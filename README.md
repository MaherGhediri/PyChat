# Versioned Python Documentation Assistant

A RAG-based assistant that helps developers find instructions for the correct version of Python (3.9 and 3.12), with strict version filtering and verifiable citations.

## Project Overview

This is a university capstone project for an AI Engineering course. The assistant:
- Ingests Python 3.9 and 3.12 documentation
- Retrieves and answers questions using hybrid search (dense + BM25)
- Strictly filters by version to prevent answering with wrong-version information
- Provides verifiable citations to the official documentation
- Exposes tools via MCP (Model Context Protocol)
- Evaluates retrieval (Recall@k, MRR) and generation quality
- Includes a fine-tuning experiment for the embedding model

## Tech Stack

- **Language**: Python 3.11+
- **Orchestration**: LangGraph (with LangChain components)
- **Vector Store**: Qdrant (local, Docker)
- **Retrieval**: Hybrid search (dense embeddings + BM25) with RRF
- **Embeddings**: `sentence-transformers` (BAAI/bge-small-en-v1.5)
- **LLM**: Configurable via environment variables (API or local via Ollama)
- **MCP Server**: FastMCP (official Python SDK)
- **Interface**: Streamlit
- **Evaluation**: Custom Recall@k/MRR, Ragas, LLM-as-judge

## Installation

1. Clone the repository:
```bash
git clone <repo-url>
cd python-docs-assistant
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys or local LLM configuration
```

4. Start Qdrant (Docker required):
```bash
docker-compose up -d
```

## Usage

### Download Documentation

```bash
python scripts/download_docs.py
```

This downloads Python 3.9 and 3.12 documentation to `data/raw/`.

### Ingest Documents

```bash
python scripts/ingest.py
```

This parses, chunks, embeds, and indexes the documentation with metadata. Re-running is idempotent.

### Run the Web Interface

```bash
streamlit run src/app/streamlit_app.py
```

### Run the MCP Server

```bash
python src/mcp_server/server.py
```

See `scripts/mcp_client_demo.py` for a client demo.

### Run Evaluation

```bash
python scripts/run_eval.py
```

This runs retrieval and generation benchmarks and saves results to `data/eval/results/`.

### Fine-tune Embeddings

```bash
python src/finetuning/train.py
```

Then re-run ingestion and evaluation to compare with baseline.

## Documentation Scope

The current ingestion includes:
- Tutorial
- Library reference (selected modules)
- "What's New" pages
- HOWTOs

See `scripts/download_docs.py` for the exact subset.

## Docker Deployment

### Quick Start with Docker

1. **Start Qdrant and the app:**
```bash
docker-compose up -d
```

2. **Access the app:**
- Streamlit UI: http://localhost:8501
- Qdrant dashboard: http://localhost:6333/dashboard

3. **Stop services:**
```bash
docker-compose down
```

### Docker Architecture

The Docker setup includes two services:

- **qdrant**: Vector database for embeddings (port 6333)
- **app**: Python application with Streamlit interface (port 8501)

### Environment Variables

Create `.env` file with your configuration:
```bash
# Copy from .env.docker
cp .env.docker .env

# Edit .env with your API keys
GOOGLE_API_KEY=your-key-here
```

### Indexing Data for Docker

If you need to re-index data for Docker Qdrant:
```bash
# Start Qdrant only
docker-compose up -d qdrant

# Index data into Docker Qdrant
python scripts/index.py --docker

# Start the app
docker-compose up -d app
```

### Testing Docker Setup

Inside the Docker container:
```bash
docker exec -it python-docs-app python scripts/test_docker.py
```

## Local Development (Without Docker)

If you prefer to run without Docker:

1. **Use local Qdrant storage:**
```bash
# Data is stored in data/processed/qdrant_data/
# No Docker required
```

2. **Run the app:**
```bash
streamlit run src/app/streamlit_app.py
```

## Project Structure

```
python-docs-assistant/
├── README.md
├── AGENT_BRIEF.md
├── .env.example
├── requirements.txt
├── docker-compose.yml
├── data/
│   ├── raw/                    # downloaded docs, per version
│   ├── processed/              # parsed sections as JSONL
│   └── eval/                   # eval questions, train/test splits
├── scripts/
│   ├── download_docs.py        # reproducible download
│   ├── ingest.py               # parse, chunk, embed, index
│   └── run_eval.py             # retrieval + generation benchmarks
├── src/
│   ├── ingestion/              # parsing, chunking, metadata
│   ├── retrieval/              # dense, bm25, hybrid, rerank
│   ├── generation/             # prompts, answer + citations
│   ├── graph/                  # LangGraph workflow
│   ├── mcp_server/             # MCP tools
│   ├── evaluation/             # metrics
│   ├── finetuning/             # fine-tune script
│   └── app/                    # Streamlit UI
├── tests/
├── notebooks/
└── report/
```

## Development

### Running Tests

```bash
pytest
```

### Commit Convention

Commits follow conventional commits with clear messages for grading:
- `feat:` new features
- `fix:` bug fixes
- `test:` test additions
- `docs:` documentation updates
- `refactor:` code refactoring

## License

MIT License
