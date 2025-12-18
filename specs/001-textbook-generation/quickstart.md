# Quickstart: AI-Native Textbook

**Feature Branch**: `001-textbook-generation`
**Date**: 2025-12-14

## Prerequisites

- Node.js 18+ (for Docusaurus)
- Python 3.11+ (for FastAPI backend)
- Git
- Accounts: Qdrant Cloud, Neon, Vercel, Railway (all free tier)

## Quick Setup

### 1. Clone and Setup Environment

```bash
# Clone repository
git clone <repo-url>
cd "book h"

# Copy environment template
cp .env.example backend/.env
```

### 2. Environment Variables

Create `backend/.env` file with:

```env
# Database (Neon PostgreSQL)
DATABASE_URL=postgresql://user:pass@host/dbname?sslmode=require

# Qdrant Cloud
QDRANT_URL=https://your-cluster.qdrant.io
QDRANT_API_KEY=your-api-key

# Auth
JWT_SECRET=generate-a-secure-random-string-min-32-chars

# LLM (OpenAI or compatible)
OPENAI_API_KEY=your-openai-key
# OPENAI_BASE_URL=https://api.openai.com/v1  # Optional, for compatible APIs

# Translation (optional - falls back to googletrans)
# GOOGLE_TRANSLATE_API_KEY=your-key

# Application
DEBUG=true
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Seed all data (chapters, quizzes)
python scripts/seed_all.py

# Verify services are accessible
python scripts/verify_services.py

# Start development server
uvicorn src.main:app --reload --port 8000
```

### 4. Frontend Setup

```bash
cd website

# Install dependencies
npm install

# Create environment file (optional)
echo "REACT_APP_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run start
```

### 5. Verify Installation

1. Backend health: `http://localhost:8000/health`
2. Frontend: `http://localhost:3000`
3. API docs: `http://localhost:8000/docs` (debug mode only)

## Project Structure

```
textbook/
├── backend/           # FastAPI backend
│   ├── src/
│   │   ├── api/       # Route handlers
│   │   ├── models/    # Database models
│   │   ├── services/  # Business logic
│   │   └── config/    # Settings
│   ├── tests/
│   └── requirements.txt
├── website/           # Docusaurus frontend
│   ├── docs/          # Chapter content (MDX)
│   ├── src/
│   │   ├── components/  # React components
│   │   └── pages/       # Custom pages
│   └── docusaurus.config.js
├── rag/               # RAG pipeline
│   ├── embeddings/    # Embedding generation
│   └── indexer/       # Qdrant indexing
└── agents/            # Reusable skills
```

## Common Commands

### Backend

```bash
# Run tests
pytest

# Run with auto-reload
uvicorn src.main:app --reload

# Generate migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

### Frontend

```bash
# Development
npm run start

# Build for production
npm run build

# Type checking
npm run typecheck
```

### RAG Pipeline

```bash
# Re-index all chapters
python -m rag.indexer.index_chapters

# Initialize Qdrant collection
python -m rag.indexer.init_collection
```

### Data Seeding

```bash
# Seed everything (chapters, quizzes, index)
python scripts/seed_all.py

# Seed chapters only
python scripts/seed_chapters.py

# Seed quizzes only
python scripts/seed_quizzes.py

# Pre-translate content
python scripts/pre_translate.py --languages ur
```

## API Quick Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/auth/signup` | POST | Register user |
| `/auth/login` | POST | Login |
| `/auth/me` | GET | Get current user |
| `/auth/profile` | PATCH | Update profile |
| `/chapters` | GET | List chapters |
| `/chapters/{slug}` | GET | Get chapter content |
| `/chapters/{slug}/summary` | GET | Get chapter summary |
| `/chapters/{slug}/translate` | GET | Get translation |
| `/chapters/languages` | GET | List supported languages |
| `/chat` | POST | Ask chatbot |
| `/chat/history` | GET | Get chat history |
| `/quiz/chapter/{slug}` | GET | Get chapter quiz |
| `/quiz/chapter/{slug}/submit` | POST | Submit quiz answers |
| `/quiz/attempts` | GET | Get quiz attempts |
| `/progress` | GET | Get reading progress |
| `/progress/{slug}` | POST | Update progress |

## Deployment

### Vercel (Frontend)

1. Connect GitHub repo to Vercel
2. Set root directory to `website`
3. Build command: `npm run build`
4. Output directory: `build`

### Railway (Backend)

1. Create new Railway project
2. Connect GitHub repo
3. Set root directory to `backend`
4. Add environment variables
5. Start command: `uvicorn src.main:app --host 0.0.0.0 --port $PORT`

### Qdrant Cloud

1. Create free cluster at cloud.qdrant.io
2. Copy cluster URL and API key to `.env`
3. Run indexing script after deployment

### Neon

1. Create free database at neon.tech
2. Copy connection string to `.env`
3. Run migrations: `alembic upgrade head`

## Troubleshooting

### Backend won't start
- Check DATABASE_URL is correct
- Verify Python 3.11+ installed
- Run `pip install -r requirements.txt`

### Qdrant connection fails
- Verify QDRANT_URL and QDRANT_API_KEY
- Check cluster is active in Qdrant Cloud dashboard

### Frontend build fails
- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (need 18+)

### Chat returns no results
- Verify embeddings indexed: check Qdrant dashboard for collection
- Re-run indexing: `python rag/indexer/index_all.py`

## Next Steps

1. Add chapter content to `website/docs/`
2. Generate embeddings for new content
3. Create quiz questions in database
4. Test authentication flow
5. Deploy to staging environment
