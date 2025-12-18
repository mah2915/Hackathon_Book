<!--
SYNC IMPACT REPORT
==================
Version change: 0.0.0 → 1.0.0
Bump rationale: MAJOR - Initial constitution creation with all principles defined

Modified principles: N/A (new document)

Added sections:
- I. Simplicity-First Design
- II. RAG-Grounded Intelligence
- III. User-Centric Experience
- IV. Modular Architecture
- V. Resource Efficiency
- VI. Production Readiness
- Deployment & Infrastructure
- Development Workflow

Removed sections: N/A (new document)

Templates requiring updates:
- .specify/templates/plan-template.md ✅ (Constitution Check section compatible)
- .specify/templates/spec-template.md ✅ (User stories align with prioritized delivery)
- .specify/templates/tasks-template.md ✅ (Phase structure supports incremental delivery)

Follow-up TODOs: None
-->

# AI-Native Textbook for Physical AI & Humanoid Robotics Constitution

## Core Principles

### I. Simplicity-First Design

All features MUST prioritize simplicity over complexity. This principle is NON-NEGOTIABLE.

- Frontend MUST be extremely simple and readable; no unnecessary abstractions
- No extra animations beyond minimal useful motion
- No overly long chapters; content MUST be short and clear only
- No complex robotics code; only educational content is permitted
- UI MUST be minimal and clean to avoid user confusion
- Book MUST be readable in under 45 minutes total

**Rationale**: Users are learners on potentially low-end devices. Complexity creates confusion and degrades performance.

### II. RAG-Grounded Intelligence

The RAG chatbot MUST answer questions ONLY from the book content. No hallucination is acceptable.

- All chatbot responses MUST be accurate, cited, and grounded in source material
- Use chunking + MiniLM embeddings for accuracy
- Vector storage MUST use Qdrant for semantic search
- Responses MUST include citations to relevant chapter sections
- If information is not in the book, the system MUST state this explicitly

**Rationale**: Educational integrity requires that AI responses are verifiable and traceable to source content.

### III. User-Centric Experience

Every feature MUST serve the learner's educational journey.

- Clean UI with fast loading and mobile-friendly design is REQUIRED
- Personalization MUST visibly improve text based on user background
- One-click Urdu translation MUST be high-quality and fast
- Auto-generated summaries, quizzes, and learning boosters per chapter
- Authentication via Better-Auth for signup/login functionality
- All interfaces MUST support low-end devices (users reading on phones)

**Rationale**: The product must feel like a REAL AI-powered education platform, not just a book.

### IV. Modular Architecture

Backend MUST be modular with clear separation of concerns.

- Use FastAPI with services and routes separation
- Clean folder structure is MANDATORY:
  - `/backend` - FastAPI services and routes
  - `/website` - Docusaurus frontend
  - `/rag` - RAG pipeline and vector operations
  - `/agents` - Reusable agent skills
- All data MUST be stored cleanly in Neon (relational) + Qdrant (vectors)
- Use reusable agent skills for extensibility

**Rationale**: Modularity enables independent development, testing, and deployment of components.

### V. Resource Efficiency

All implementations MUST work within free-tier constraints.

- MUST work on free tiers: Qdrant Cloud free tier, Neon free tier
- Token usage MUST be managed through phased implementation
- Implement health checks and logging for error prevention
- Avoid heavy dependencies that impact performance
- MUST support deployment demo within 90 seconds recording

**Rationale**: Cost constraints are real; the system must deliver value without requiring paid infrastructure.

### VI. Production Readiness

All code MUST be deployment-ready with proper observability.

- Add health checks for all services
- Implement structured logging for debugging
- All deployment targets are fixed:
  - Frontend → Vercel
  - Backend → Railway
  - Vectors → Qdrant Cloud
  - Database → Neon
- Fully deployed URLs MUST be live and stable

**Rationale**: Production deployment is a success criterion; code without deployment capability is incomplete.

## Deployment & Infrastructure

The following deployment architecture is MANDATORY:

| Component | Platform | Tier |
|-----------|----------|------|
| Frontend (Docusaurus) | Vercel | Free |
| Backend (FastAPI) | Railway | Free/Starter |
| Vector Database | Qdrant Cloud | Free |
| Relational Database | Neon | Free |

**Infrastructure Constraints**:
- All services MUST work within free tier limits
- Backend MUST expose health check endpoints
- Frontend MUST achieve fast loading times
- Mobile-first responsive design is REQUIRED

## Development Workflow

### Definition of Done

A feature is complete ONLY when ALL of the following are true:

- [ ] All chapters visible and readable in Docusaurus
- [ ] Chatbot fully functional with grounded answers
- [ ] Authentication + personalization + translation working
- [ ] Quizzes + summaries per chapter generated
- [ ] Fully deployed URLs live and stable
- [ ] 90-second demo can be recorded successfully

### User Story Priority Order

Implementation MUST follow this priority:

1. **P1**: As a learner, I want to read the textbook smoothly
2. **P2**: As a learner, I want to ask the chatbot questions
3. **P3**: As a learner, I want personalized content based on my background
4. **P4**: As a learner, I want Urdu translation
5. **P5**: As a learner, I want summaries + quizzes
6. **P6**: As an admin, I want clean architecture and deployment

### Risk Mitigation

| Risk | Mitigation |
|------|------------|
| RAG low accuracy | Use chunking + MiniLM embeddings |
| Token usage high | Implement in phases |
| User confusion | Keep UI minimal and clean |
| Backend errors | Add health checks + logging |

## Governance

This constitution supersedes all other development practices for this project.

**Amendment Procedure**:
1. Proposed changes MUST be documented with rationale
2. Changes require explicit approval before implementation
3. All amendments MUST include a migration plan for affected code
4. Version number MUST be updated according to semantic versioning

**Versioning Policy**:
- MAJOR: Backward-incompatible principle changes or removals
- MINOR: New principles or materially expanded guidance
- PATCH: Clarifications, wording fixes, non-semantic refinements

**Compliance Review**:
- All PRs/reviews MUST verify compliance with these principles
- Complexity MUST be justified against Simplicity-First principle
- Use CLAUDE.md for runtime development guidance

**Version**: 1.0.0 | **Ratified**: 2025-12-13 | **Last Amended**: 2025-12-13
