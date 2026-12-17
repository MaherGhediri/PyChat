# Docker Setup for PyChat

## Overview

This document describes the Docker deployment setup for PyChat, including
the Python application and Qdrant vector database.

## Services

### 1. Qdrant (Vector Database)

- **Image**: `qdrant/qdrant:v1.7.4`
- **Port**: 6333 (REST API), 6334 (gRPC)
- **Storage**: Persistent volume `qdrant_data`
- **Purpose**: Stores 384-dimensional embeddings for 24,048 documentation chunks

### 2. Python Application

- **Base Image**: `python:3.12-slim`
- **Port**: 8501 (Streamlit)
- **Purpose**: Runs the Streamlit web interface and MCP server

## Quick Start

### Prerequisites

- Docker Desktop installed and running
- `.env` file with API keys (copy from `.env.docker`)

### Start Services

```bash
# Start both services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Access Services

- **Streamlit UI**: http://localhost:8501
- **Qdrant Dashboard**: http://localhost:6333/dashboard

## Configuration

### Environment Variables

Create `.env` file:

```bash
# Qdrant (Docker service name)
QDRANT_HOST=qdrant
QDRANT_PORT=6333

# LLM (Google Gemini - recommended)
GOOGLE_API_KEY=your-api-key
GOOGLE_MODEL=gemini-3.5-flash-lite

# Alternative: OpenAI
# OPENAI_API_KEY=your-key
# LLM_MODEL=gpt-4o-mini

# Alternative: Ollama (local)
# OLLAMA_BASE_URL=http://localhost:11434
```

### Data Persistence

- **Qdrant data**: Stored in Docker volume `qdrant_data`
- **Application data**: Mounted from `./data/processed` and `./data/eval`

## Indexing Data

### Option 1: Use existing local data

If you already have indexed data locally:

```bash
# Copy data to Docker volume
docker cp data/processed/qdrant_data/. python-docs-qdrant:/qdrant/storage/
```

### Option 2: Re-index for Docker

```bash
# Start Qdrant only
docker-compose up -d qdrant

# Wait for Qdrant to be ready
sleep 10

# Index data into Docker Qdrant
python scripts/index.py --docker

# Start the app
docker-compose up -d app
```

## Testing

### Test Docker setup

```bash
# Inside the container
docker exec -it python-docs-app python scripts/test_docker.py
```

### Test the app

1. Open http://localhost:8501
2. Ask a question: "How do I parse TOML?"
3. Verify citations appear

## Troubleshooting

### Qdrant connection issues

```bash
# Check if Qdrant is running
docker-compose ps

# Check Qdrant logs
docker-compose logs qdrant

# Restart Qdrant
docker-compose restart qdrant
```

### App connection issues

```bash
# Check if app can reach Qdrant
docker exec python-docs-app ping qdrant

# Check app logs
docker-compose logs app
```

### Data not found

```bash
# Check if data volumes are mounted
docker exec python-docs-app ls -la /app/data/processed/

# Check Qdrant collection
docker exec python-docs-app python -c "from src.retrieval import QdrantStore; q=QdrantStore(docker_mode=True); print(q.get_count())"
```

## File Structure

```
PyChat/
├── Dockerfile              # Python app container
├── docker-compose.yml      # Service orchestration
├── .dockerignore          # Files to exclude from build
├── .env.docker            # Docker environment template
├── scripts/
│   └── test_docker.py     # Docker setup test
└── data/
    └── processed/         # Mounted into container
```

## Development Workflow

### Local development (recommended)

For development, run locally without Docker:

```bash
# Use local Qdrant storage
python scripts/index.py

# Run app
streamlit run src/app/streamlit_app.py
```

### Docker deployment

For deployment or teacher demo:

```bash
# Build and start
docker-compose up -d --build

# Access app
# http://localhost:8501
```

## Performance Notes

- **Qdrant**: Local mode recommended for <20k points; Docker mode for larger datasets
- **Embeddings**: CPU-only generation takes ~35-40 minutes for 24k chunks
- **App**: First load takes ~10-20 seconds (model loading)

## Security

- Never commit `.env` file with real API keys
- Use `.env.docker` as template
- Keep API keys secure in environment variables

## Support

For issues:

1. Check logs: `docker-compose logs`
2. Run test: `docker exec python-docs-app python scripts/test_docker.py`
3. Verify environment: `docker exec python-docs-app env | grep QDRANT`
