# Tasks: AI-Native Textbook Generation

**Input**: Design documents from `/specs/001-textbook-generation/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, contracts/api.yaml, research.md, quickstart.md

**Tests**: Tests are NOT explicitly requested in the specification. Test tasks are omitted.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `website/src/`, `website/docs/`
- **RAG**: `rag/`
- **Agents**: `agents/`

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Initialize project structure and dependencies

- [x] T001 Create root project structure with /backend, /website, /rag, /agents directories
- [x] T002 [P] Initialize Python backend with FastAPI in backend/requirements.txt
- [x] T003 [P] Initialize Docusaurus project in website/ with npm
- [x] T004 [P] Create backend/src/__init__.py and backend/src/main.py with FastAPI app
- [x] T005 [P] Create backend/src/config/settings.py with Pydantic settings for env vars
- [x] T006 [P] Create .env.example with DATABASE_URL, QDRANT_URL, QDRANT_API_KEY, JWT_SECRET
- [x] T007 [P] Configure CORS middleware in backend/src/main.py for frontend origin
- [x] T008 Implement health check endpoint GET /health in backend/src/api/health.py

**Checkpoint**: Backend and frontend projects initialized, health endpoint working

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database, auth, and core infrastructure needed by ALL user stories

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T009 Create SQLAlchemy database connection in backend/src/config/database.py
- [x] T010 Create Alembic migrations setup in backend/alembic/
- [x] T011 [P] Create User model in backend/src/models/user.py with email, password_hash, expertise_level, programming_experience fields
- [x] T012 [P] Create Chapter model in backend/src/models/chapter.py with order, title, slug, content_beginner/intermediate/expert, summary fields
- [x] T013 Create initial migration for User and Chapter tables in backend/alembic/versions/
- [x] T014 [P] Implement auth service with Better-Auth in backend/src/services/auth_service.py (signup, login, logout, JWT)
- [x] T015 [P] Create auth middleware for JWT validation in backend/src/middleware/auth.py
- [x] T016 Implement auth routes POST /auth/signup, /auth/login, /auth/logout, GET /auth/me in backend/src/api/auth.py
- [x] T017 [P] Create Qdrant client wrapper in rag/client.py with connection to Qdrant Cloud
- [x] T018 [P] Create MiniLM embedding generator in rag/embeddings/generator.py using sentence-transformers
- [x] T019 Create Qdrant collection initialization script in rag/indexer/init_collection.py

**Checkpoint**: Foundation ready - Database connected, auth working, Qdrant ready

---

## Phase 3: User Story 1 - Read Textbook Content (Priority: P1)

**Goal**: Learners can read 6-8 chapters smoothly with mobile-friendly display

**Independent Test**: Navigate all chapters, verify <2s load, mobile responsive, progress indicator visible

### Implementation for User Story 1

- [x] T020 [P] [US1] Create UserProgress model in backend/src/models/user_progress.py with user_id, chapter_id, completed, last_position, time_spent fields
- [x] T021 [US1] Create migration for UserProgress table in backend/alembic/versions/
- [x] T022 [P] [US1] Implement chapter service in backend/src/services/chapter_service.py (list_chapters, get_chapter_by_slug)
- [x] T023 [P] [US1] Implement progress service in backend/src/services/progress_service.py (get_progress, update_progress)
- [x] T024 [US1] Implement chapter routes GET /chapters, GET /chapters/{slug} in backend/src/api/chapters.py
- [x] T025 [US1] Implement progress routes GET /progress, POST /progress/{chapter_slug} in backend/src/api/progress.py
- [x] T026 [P] [US1] Create sample chapter MDX content for 6 chapters in website/docs/chapters/
- [x] T027 [P] [US1] Configure Docusaurus sidebar for chapter navigation in website/sidebars.js
- [x] T028 [US1] Create ChapterPage component with progress tracking in website/src/components/ChapterPage.tsx
- [x] T029 [US1] Create ProgressIndicator component in website/src/components/ProgressIndicator.tsx
- [x] T030 [US1] Style chapters for mobile-first responsive design in website/src/css/custom.css
- [x] T031 [US1] Create chapter seeding script in backend/scripts/seed_chapters.py

**Checkpoint**: User Story 1 complete - Chapters readable, progress tracked, mobile-friendly

---

## Phase 4: User Story 2 - Ask Chatbot Questions (Priority: P2)

**Goal**: Learners can ask questions and get grounded answers with citations from book content

**Independent Test**: Ask questions, verify answers cite chapters, test "not in book" response

### Implementation for User Story 2

- [x] T032 [P] [US2] Create ChatMessage model in backend/src/models/chat_message.py with user_id, chapter_id, query, response, citations, is_grounded fields
- [x] T033 [US2] Create migration for ChatMessage table in backend/alembic/versions/
- [x] T034 [P] [US2] Create chapter chunking utility in rag/indexer/chunker.py (200-500 tokens, 50 overlap)
- [x] T035 [US2] Create chapter indexing script in rag/indexer/index_chapters.py to embed and store chunks in Qdrant
- [x] T036 [P] [US2] Implement RAG retriever in rag/retriever/retriever.py (query embedding, Qdrant search, top-k=5)
- [x] T037 [US2] Implement chat service in backend/src/services/chat_service.py (RAG query, grounding check, citation extraction)
- [x] T038 [US2] Implement chat routes POST /chat, GET /chat/history in backend/src/api/chat.py
- [x] T039 [P] [US2] Create ChatWidget React component in website/src/components/ChatWidget.tsx
- [x] T040 [US2] Create ChatMessage display component in website/src/components/ChatMessage.tsx with citation links
- [x] T041 [US2] Integrate ChatWidget into chapter pages in website/src/components/ChapterPage.tsx
- [x] T042 [US2] Add "not in textbook" response handling in backend/src/services/chat_service.py

**Checkpoint**: User Story 2 complete - Chatbot answers from book with citations

---

## Phase 5: User Story 3 - Personalized Content (Priority: P3)

**Goal**: Content adapts to user expertise level (beginner/intermediate/expert)

**Independent Test**: Create accounts with different levels, verify content visibly differs

### Implementation for User Story 3

- [x] T043 [P] [US3] Add profile update route PATCH /auth/profile in backend/src/api/auth.py
- [x] T044 [US3] Update chapter service to return content based on user expertise_level in backend/src/services/chapter_service.py
- [x] T045 [P] [US3] Create onboarding flow component in website/src/components/Onboarding.tsx (expertise selection)
- [x] T046 [P] [US3] Create user profile settings page in website/src/pages/profile.tsx
- [x] T047 [US3] Update ChapterPage to fetch personalized content in website/src/components/ChapterPage.tsx
- [x] T048 [US3] Create content variants for at least 2 chapters (beginner/intermediate/expert) in backend seed data

**Checkpoint**: User Story 3 complete - Content personalized by expertise level

---

## Phase 6: User Story 4 - Urdu Translation (Priority: P4)

**Goal**: One-click Urdu translation for all chapters within 3 seconds

**Independent Test**: Click translate button, verify Urdu appears <3s, toggle back to English

### Implementation for User Story 4

- [x] T049 [P] [US4] Create Translation model in backend/src/models/translation.py with chapter_id, language, content_hash, translated_content, expertise_level fields
- [x] T050 [US4] Create migration for Translation table in backend/alembic/versions/
- [x] T051 [P] [US4] Implement translation service in backend/src/services/translation_service.py (Google Translate API wrapper, caching)
- [x] T052 [US4] Implement translation route GET /chapters/{slug}/translate in backend/src/api/translation.py
- [x] T053 [P] [US4] Create TranslateButton component in website/src/components/TranslateButton.tsx
- [x] T054 [US4] Integrate translation toggle into ChapterPage in website/src/components/ChapterPage.tsx
- [x] T055 [US4] Create translation pre-generation script in backend/scripts/pre_translate.py
- [x] T056 [US4] Add loading indicator and error handling for translation in website/src/components/TranslateButton.tsx

**Checkpoint**: User Story 4 complete - Urdu translation working with caching

---

## Phase 7: User Story 5 - Summaries and Quizzes (Priority: P5)

**Goal**: Auto-generated summaries and 5-10 quiz questions per chapter

**Independent Test**: View summary, take quiz, verify score and explanations shown

### Implementation for User Story 5

- [x] T057 [P] [US5] Create Quiz model in backend/src/models/quiz.py with chapter_id, title, question_count fields
- [x] T058 [P] [US5] Create Question model in backend/src/models/question.py with quiz_id, question_text, options, correct_answer, explanation fields
- [x] T059 [P] [US5] Create QuizAttempt model in backend/src/models/quiz_attempt.py with user_id, quiz_id, score, total_questions, answers fields
- [x] T060 [US5] Create migration for Quiz, Question, QuizAttempt tables in backend/alembic/versions/
- [x] T061 [P] [US5] Implement quiz service in backend/src/services/quiz_service.py (get_quiz, submit_quiz, get_attempts)
- [x] T062 [US5] Implement summary route GET /chapters/{slug}/summary in backend/src/api/chapters.py
- [x] T063 [US5] Implement quiz routes GET /chapters/{slug}/quiz, POST /chapters/{slug}/quiz/submit, GET /quiz/attempts in backend/src/api/quiz.py
- [x] T064 [P] [US5] Create SummaryCard component in website/src/components/SummaryCard.tsx
- [x] T065 [P] [US5] Create QuizWidget component in website/src/components/QuizWidget.tsx
- [x] T066 [US5] Create QuizResult component with score and explanations in website/src/components/QuizResult.tsx
- [x] T067 [US5] Integrate Summary and Quiz into chapter pages in website/src/components/ChapterPage.tsx
- [x] T068 [US5] Create quiz seeding script with sample questions in backend/scripts/seed_quizzes.py

**Checkpoint**: User Story 5 complete - Summaries and quizzes per chapter

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T069 [P] Add structured logging with Python logging in backend/src/config/logging.py
- [x] T070 [P] Add error handling middleware in backend/src/middleware/error_handler.py
- [x] T071 [P] Create deployment configuration for Railway in backend/railway.toml
- [x] T072 [P] Create deployment configuration for Vercel in website/vercel.json
- [x] T073 Configure Docusaurus for production build in website/docusaurus.config.ts
- [x] T074 [P] Add environment variable validation on startup in backend/src/config/settings.py
- [x] T075 Create comprehensive seed script combining all seeders in backend/scripts/seed_all.py
- [x] T076 [P] Add rate limiting middleware for auth endpoints in backend/src/middleware/rate_limit.py
- [x] T077 Verify all endpoints work with Qdrant and Neon connections in deployed environment
- [x] T078 Run quickstart.md validation to ensure setup instructions work

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (Read): Can start after Foundational
  - US2 (Chat): Can start after Foundational (parallel with US1)
  - US3 (Personalized): Depends on US1 (needs chapter routes)
  - US4 (Translation): Depends on US1 (needs chapter routes)
  - US5 (Quizzes): Depends on US1 (needs chapter routes)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

```
Phase 2 (Foundational)
        │
        ▼
   ┌────┴────┐
   │         │
   ▼         ▼
  US1       US2
   │         │
   ├─────────┤
   │         │
   ▼         ▼
  US3       US4
   │
   ▼
  US5
```

### Within Each User Story

- Models before services
- Services before routes
- Backend before frontend components
- Core implementation before integration

### Parallel Opportunities

**Phase 1 (parallel after T001)**:
- T002, T003, T004, T005, T006, T007 (all parallel)

**Phase 2 (parallel groups)**:
- T011, T012 (models parallel)
- T014, T015, T017, T018 (services parallel after models)

**Phase 3 - US1 (parallel groups)**:
- T020, T022, T023, T026, T027 (parallel)

**Phase 4 - US2 (parallel groups)**:
- T032, T034, T036, T039 (parallel)

---

## Parallel Example: User Story 1

```bash
# Launch models in parallel:
Task: "Create UserProgress model in backend/src/models/user_progress.py"
Task: "Create sample chapter MDX content in website/docs/chapters/"

# After models, launch services in parallel:
Task: "Implement chapter service in backend/src/services/chapter_service.py"
Task: "Implement progress service in backend/src/services/progress_service.py"

# After services, launch routes and frontend:
Task: "Implement chapter routes in backend/src/api/chapters.py"
Task: "Create ChapterPage component in website/src/components/ChapterPage.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (auth, database, Qdrant)
3. Complete Phase 3: User Story 1 (Read Chapters)
4. **STOP and VALIDATE**: Test chapter reading independently
5. Deploy to staging if ready

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 (Read) → Test → Deploy (MVP!)
3. Add US2 (Chat) → Test → Deploy
4. Add US3 (Personalized) → Test → Deploy
5. Add US4 (Translation) → Test → Deploy
6. Add US5 (Quizzes) → Test → Deploy
7. Polish phase → Final deployment

### Parallel Team Strategy

With multiple developers:
1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Read)
   - Developer B: User Story 2 (Chat)
3. After US1 complete:
   - Developer A: User Story 3 (Personalized)
   - Developer C: User Story 4 (Translation)
4. After US3 complete:
   - Developer A: User Story 5 (Quizzes)

---

## Summary

| Phase | Story | Task Count | Parallel Tasks |
|-------|-------|------------|----------------|
| 1 | Setup | 8 | 6 |
| 2 | Foundational | 11 | 6 |
| 3 | US1 - Read | 12 | 5 |
| 4 | US2 - Chat | 11 | 5 |
| 5 | US3 - Personalized | 6 | 3 |
| 6 | US4 - Translation | 8 | 3 |
| 7 | US5 - Quizzes | 12 | 5 |
| 8 | Polish | 10 | 6 |
| **Total** | | **78** | **39** |

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 (US1) = 31 tasks
**Suggested first delivery**: Chapters readable with progress tracking

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- US6 (Authentication) is embedded in Foundational phase as it's required by all personalized features
