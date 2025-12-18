---
id: 001
title: Initial Constitution Creation
stage: constitution
date: 2025-12-13
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 001-textbook-generation
user: maham
command: /sp.constitution
labels: ["constitution", "project-setup", "principles"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

# Project Constitution: AI-Native Textbook for Physical AI & Humanoid Robotics
## 1. Mission
Build a fully AI-native, interactive, intelligent textbook that teaches the Physical Al & Humanoid Robotics course.
The product must be fast, simple, beautiful, and feel like a REAL Al-powered education platform - not just a book.
## 2. Core Deliverables
1. A Docusaurus-based interactive textbook with 6-8 short,
clean, modern chapters.
2. A fully functional RAG chatbot answering questions ONLY from the book.
3. User authentication (signup/login) using Better-Auth.
4. Personalized chapter content based on user background.
5. One-click Urdu translation for every chapter.
6. Auto-generated summaries, quizzes, and learning boosters.
## 3. Success Criteria
- Clean UI, fast loading, mobile-friendly.
Book readable in < 45 minutes total.
RAG answers accurate, cited, and grounded.
• Personalization visibly improves text.
Urdu translation high-quality and fast.
- Fully deployed:
- Frontend - Vercel
- Backend → Railway
- Vectors → Qdrant
- Database → Neon
## 4. Non-Goals
No extra animations beyond minimal useful motion.
- No overly long chapters (short + clear only).
- No complex robotics code - only education content.
## 5. Architecture Principles
- Keep frontend extremely simple, readable.
- Keep backend modular (FastAPI + services + routes).
- All data must be stored cleanly in Neon + drant.
- Use clean folder structure:
- /backend
- */website
- "/rag*
- /agents
- Use reusable agent skills for bonus scoring.
## 6. User Stories (Prioritized)
1. As a learner, I want to read the textbook smoothly.
2. As a learner, I want to ask the chatbot questions.
3. As a learner, I want personalized content based on my background.
4. As a learner, I want Urdu translation.
5. As a learner, I want summaries + quizzes.
6. As an admin, I want clean architecture and deployment.
## 7. Constraints
- Must work on free tiers (Qdrant + Neon) -
- Must deploy within 90 seconds demo recording.
- Must support low-end devices (users reading on phones).
- Must avoid complexity and heavy dependencies.
## 8. Risks & Mitigation
*RAG low accuracy* → use chunking + MiniLM embeddings.
*Token usage high* → implement in phases.
*User confusion* → keep UI minimal and clean.
*Backend errors* - add health checks + logging.
## 9. Definition of Done
- All chapters visible and readable.
- Chatbot fully functional with grounded answers.
- Auth + personalization + translation working.
- Quizzes + summaries per chapter generated.
- Fully deployed URLs live and stable.
- 90-second demo recorded.

## Response snapshot

Created project constitution v1.0.0 with 6 core principles:
1. Simplicity-First Design - NON-NEGOTIABLE simplicity in all features
2. RAG-Grounded Intelligence - Chatbot answers ONLY from book content
3. User-Centric Experience - Learner journey focus with personalization
4. Modular Architecture - FastAPI backend with clean folder structure
5. Resource Efficiency - Free-tier compatible (Qdrant, Neon, Vercel, Railway)
6. Production Readiness - Deployment-ready with health checks and logging

Added Deployment & Infrastructure section with platform mappings and Development Workflow section with Definition of Done, User Story priorities, and Risk Mitigation table.

## Outcome

- ✅ Impact: Project constitution established; all development now has governance framework
- 🧪 Tests: N/A (documentation artifact)
- 📁 Files: .specify/memory/constitution.md (created)
- 🔁 Next prompts: /sp.specify for first feature, /sp.plan for architecture
- 🧠 Reflection: User provided comprehensive requirements; mapped to 6 principles with MUST/SHOULD language

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS - All placeholders filled, version line matches report, dates in ISO format
- Prompt variant (if applicable): Standard /sp.constitution execution
- Next experiment (smallest change to try): N/A - Initial constitution created successfully
