# Research: AI-Native Textbook Generation

**Feature Branch**: `001-textbook-generation`
**Date**: 2025-12-13
**Status**: Complete

## Research Areas

### 1. Docusaurus for Interactive Textbook

**Decision**: Use Docusaurus 3.x as the frontend framework

**Rationale**:
- Purpose-built for documentation and educational content
- Markdown-first approach aligns with content creation workflow
- Built-in responsive design and mobile support
- Static site generation enables free Vercel deployment
- Plugin ecosystem for custom React components (chatbot, quiz)
- SEO-friendly with fast page loads

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| Next.js | Overkill for documentation-style content; more complex setup |
| GitBook | Less customizable; limited free tier features |
| VuePress | Smaller ecosystem; Vue instead of React |
| Plain React | Would require building documentation features from scratch |

**Best Practices**:
- Use MDX for embedding React components in chapters
- Implement swizzling for custom theme components
- Use Docusaurus versioning only if content updates frequently
- Leverage algolia/local search for chapter navigation

---

### 2. RAG Architecture with Qdrant + MiniLM

**Decision**: MiniLM (all-MiniLM-L6-v2) embeddings with Qdrant Cloud vector store

**Rationale**:
- MiniLM produces 384-dimension embeddings (small, fast)
- Sentence-transformers library is well-documented
- Qdrant Cloud free tier: 1GB storage, sufficient for 6-8 chapters
- Qdrant supports filtering by chapter for scoped searches
- Low latency (<100ms) for retrieval

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| OpenAI embeddings | Costs per API call; violates free-tier constraint |
| Pinecone | Free tier more limited; Qdrant has better Python SDK |
| ChromaDB | No managed cloud option; would need self-hosting |
| FAISS | No managed service; requires self-hosting |

**Best Practices**:
- Chunk chapters into 200-500 token segments with overlap
- Store chunk metadata: chapter_id, section_title, position
- Use cosine similarity with top-k=5 retrieval
- Implement re-ranking if accuracy issues arise
- Cache frequent queries to reduce API calls

**Chunking Strategy**:
```
Chapter → Sections → Paragraphs (200-500 tokens each)
Overlap: 50 tokens between chunks
Metadata: {chapter_id, section_id, title, position}
```

---

### 3. Better-Auth Integration

**Decision**: Use Better-Auth for email/password authentication

**Rationale**:
- Lightweight, TypeScript-first auth library
- Supports email/password out of the box
- Session management with JWT or database sessions
- Easy integration with React/Docusaurus
- Self-hosted, no external auth provider costs

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| Auth0 | Free tier limited; external dependency |
| Clerk | Paid after free tier; overkill for simple auth |
| NextAuth | Designed for Next.js, not Docusaurus |
| Firebase Auth | Google dependency; more complex setup |

**Best Practices**:
- Use database sessions (Neon) for persistence
- Implement email verification for signup
- Add rate limiting on auth endpoints
- Store hashed passwords (bcrypt/argon2)
- JWT for API authentication between frontend and backend

---

### 4. Translation Service for Urdu

**Decision**: Use Google Translate API (free tier) or LibreTranslate (self-hosted fallback)

**Rationale**:
- Google Translate has good Urdu support
- Free tier: 500,000 characters/month (sufficient for 6-8 chapters)
- LibreTranslate as fallback if limits exceeded
- Can cache translations to minimize API calls

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| DeepL | No Urdu support |
| Azure Translator | More complex setup; paid after free tier |
| Custom model | Training data requirements; complexity |

**Best Practices**:
- Cache all translations in Neon database
- Translate at chapter level, store both versions
- Pre-translate chapters during build/deploy
- Only use API for on-demand translation of dynamic content
- Handle technical terms with glossary (transliteration list)

**Caching Strategy**:
```
translations table:
- chapter_id (FK)
- language (en/ur)
- content_hash (for invalidation)
- translated_content
- created_at
```

---

### 5. Quiz Generation

**Decision**: Pre-generate quizzes using LLM during content preparation, store in database

**Rationale**:
- Avoids runtime LLM costs
- Consistent quiz quality with human review
- Fast quiz delivery (no generation latency)
- Can vary questions on retake from pool

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| Runtime LLM generation | Token costs; latency; consistency issues |
| Manual quiz creation | Time-consuming; doesn't scale |
| Random question banks | May not align with chapter content |

**Best Practices**:
- Generate 15-20 questions per chapter, show 5-10
- Question types: multiple choice, true/false
- Store correct answers and explanations
- Track user attempts for analytics
- Shuffle question order on retake

---

### 6. Personalization Strategy

**Decision**: Content variants stored per chapter with background-based selection

**Rationale**:
- Simple implementation: 3 variants per chapter (beginner/intermediate/expert)
- Selection based on user profile background field
- No runtime generation needed
- Visible difference in content complexity

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| Runtime LLM adaptation | Token costs; latency; inconsistency |
| Single content + highlights | Less visible personalization |
| Adaptive learning paths | Too complex for MVP |

**Best Practices**:
- Store variants as separate MDX files or database records
- Beginner: more examples, simpler language, foundational concepts
- Expert: skip basics, advanced terminology, deeper technical content
- Allow users to switch levels from profile settings

---

### 7. Deployment Architecture

**Decision**: Vercel (frontend) + Railway (backend) + Qdrant Cloud + Neon

**Rationale**:
- All platforms have generous free tiers
- Vercel: automatic Docusaurus deployment from Git
- Railway: easy FastAPI deployment with environment variables
- Qdrant Cloud: managed vector database
- Neon: serverless PostgreSQL with auto-suspend

**Free Tier Limits**:
| Service | Free Tier | Sufficient? |
|---------|-----------|-------------|
| Vercel | 100GB bandwidth/month | ✅ Yes |
| Railway | $5 credit/month | ✅ Yes (low traffic) |
| Qdrant | 1GB storage | ✅ Yes (6-8 chapters) |
| Neon | 0.5GB storage, 3GB bandwidth | ✅ Yes |

**Best Practices**:
- Use environment variables for all secrets
- Implement health check endpoints
- Set up CI/CD with GitHub Actions
- Monitor free tier usage with alerts

---

## Summary of Decisions

| Area | Decision | Key Benefit |
|------|----------|-------------|
| Frontend | Docusaurus 3.x | Documentation-optimized, free hosting |
| Backend | FastAPI + Python 3.11 | Async, lightweight, Railway-compatible |
| Embeddings | MiniLM (all-MiniLM-L6-v2) | Small, fast, sufficient accuracy |
| Vectors | Qdrant Cloud | Free tier, good Python SDK |
| Database | Neon PostgreSQL | Serverless, free tier |
| Auth | Better-Auth | Lightweight, self-hosted |
| Translation | Google Translate API | Good Urdu support, free tier |
| Quizzes | Pre-generated + stored | No runtime costs |
| Personalization | Content variants | Simple, visible difference |

## Open Items

None - all technical decisions resolved.
