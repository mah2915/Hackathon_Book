# Implementation Plan: AI-Native Textbook Generation

**Branch**: `001-textbook-generation` | **Date**: 2025-12-13 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-textbook-generation/spec.md`

## Summary

Build an AI-native interactive textbook for Physical AI & Humanoid Robotics featuring:
- Docusaurus-based frontend with 6-8 clean, mobile-friendly chapters
- RAG chatbot powered by Qdrant + MiniLM embeddings answering ONLY from book content
- User authentication via Better-Auth with personalization based on background
- One-click Urdu translation and auto-generated summaries/quizzes per chapter

Technical approach: Multi-service architecture with Docusaurus frontend (Vercel), FastAPI backend (Railway), Qdrant vectors, and Neon PostgreSQL, all on free tiers.

## Technical Context

**Language/Version**: Python 3.11 (backend), TypeScript/React (frontend via Docusaurus)
**Primary Dependencies**: FastAPI, Docusaurus 3.x, Better-Auth, sentence-transformers (MiniLM), Qdrant client
**Storage**: Neon PostgreSQL (relational), Qdrant Cloud (vectors)
**Testing**: pytest (backend), Jest (frontend)
**Target Platform**: Web (mobile-first responsive)
**Project Type**: Web application (frontend + backend + RAG services)
**Performance Goals**: <2s chapter load, <3s translation, 100 concurrent users
**Constraints**: Free tier limits only, <45 min total read time, mobile 320px+ support
**Scale/Scope**: 6-8 chapters, ~100 concurrent users, single deployment region

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status |
|-----------|-------------|--------|
| I. Simplicity-First | No unnecessary abstractions, minimal UI, <45 min read | ✅ PASS |
| II. RAG-Grounded | Chatbot answers ONLY from book, citations required | ✅ PASS |
| III. User-Centric | Mobile-friendly, personalization, Urdu translation | ✅ PASS |
| IV. Modular Architecture | /backend, /website, /rag, /agents structure | ✅ PASS |
| V. Resource Efficiency | Free tiers only (Qdrant, Neon, Vercel, Railway) | ✅ PASS |
| VI. Production Readiness | Health checks, logging, stable deployment | ✅ PASS |

**Gate Status**: ✅ ALL PASSED - Proceed to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/001-textbook-generation/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (API specs)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/          # SQLAlchemy/Pydantic models
│   ├── services/        # Business logic (auth, rag, translation, quiz)
│   ├── api/             # FastAPI routes
│   └── config/          # Settings and environment
├── tests/
│   ├── contract/        # API contract tests
│   ├── integration/     # Service integration tests
│   └── unit/            # Unit tests
└── requirements.txt

website/
├── docs/                # Docusaurus markdown chapters
├── src/
│   ├── components/      # React components (chatbot, quiz, translation)
│   ├── pages/           # Custom pages (auth, profile)
│   └── theme/           # Theme customizations
├── static/              # Static assets
└── docusaurus.config.js

rag/
├── embeddings/          # MiniLM embedding generation
├── indexer/             # Qdrant indexing scripts
└── retriever/           # RAG retrieval logic

agents/
└── skills/              # Reusable agent skills (bonus)
```

**Structure Decision**: Web application structure with separate backend (FastAPI), website (Docusaurus), rag (vector operations), and agents (extensibility) directories as mandated by constitution.

## Complexity Tracking

> No violations - all choices align with constitution principles.

| Decision | Justification |
|----------|---------------|
| 4 top-level directories | Constitution mandates /backend, /website, /rag, /agents |
| Docusaurus for frontend | Simplest static site generator for documentation-style content |
| FastAPI for backend | Lightweight, async, free Railway deployment |
| MiniLM embeddings | Small model, fast inference, sufficient for educational RAG |
