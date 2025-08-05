# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Database Setup
```bash
# Start PostgreSQL Vector DB (pgvector on port 5435)
cd ../docker && docker-compose up -d postgres-pgvector

# Start Redis cache
cd ../docker && docker-compose up -d redis

# Check database connection
psql -h localhost -p 5432 -U postgres -d postgres  # Local PostgreSQL
psql -h localhost -p 5435 -U myuser -d mydb  # Vector DB
```

### Application Startup
```bash
# Start LangChain service
python main.py

# Run news pipeline manually
python bitcoin_news_pipeline.py --limit 20

# Run specific pipeline tests
python test_pipeline.py
python test_vector_search.py
python test_dual_search.py
```

### Database Password Configuration
The PostgreSQL connection requires a password. Update the `.env` file:
- `POSTGRES_PASSWORD=569912` for local PostgreSQL (port 5432)
- Vector DB (port 5435) uses: user=myuser, password=mypassword

## Architecture Overview

### Dual Database System
- **PgVector DB** (port 5435): Stores article summaries with vector embeddings for similarity search
- **Local PostgreSQL** (port 5432): Stores full article content and metadata

### Core Services
- `DualDatabaseService`: Manages both databases, handles data storage and retrieval
- `CustomCryptoAgent`: LangChain-based AI agent with multiple tools
- `VectorService`: Handles vector embeddings and similarity search
- `NewsPipeline`: Orchestrates news collection, processing, and storage

### Data Flow
1. News collection via NewsData.io API or RSS feeds
2. Content crawling with newspaper3k
3. Summarization using OpenAI GPT-3.5 Turbo
4. Vector embedding generation with text-embedding-ada-002
5. Dual storage: summaries in PgVector, full content in PostgreSQL

### Key Components
- **FastAPI service** (main.py): REST API endpoints for chat, news search, pipeline management
- **Bitcoin News Pipeline**: Automated news collection and processing
- **RAG System**: Retrieval-Augmented Generation for contextual responses
- **Multi-tool Agent**: Price checking, news search, market data tools

### Environment Requirements
- Python 3.x with FastAPI, LangChain, OpenAI, psycopg2, newspaper3k
- Docker for PgVector and Redis containers
- OpenAI API key for embeddings and chat completions
- NewsData.io API key for news collection

### Common Patterns
- Async/await for I/O operations
- Error handling with fallback mechanisms (e.g., RSS when API fails)
- Logging throughout all services
- Vector similarity search with cosine distance
- Session-based conversation memory in the chat agent