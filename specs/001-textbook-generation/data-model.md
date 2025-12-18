# Data Model: AI-Native Textbook Generation

**Feature Branch**: `001-textbook-generation`
**Date**: 2025-12-13
**Storage**: Neon PostgreSQL (relational) + Qdrant Cloud (vectors)

## Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────────┐       ┌─────────────┐
│    User     │───────│  UserProgress   │───────│   Chapter   │
└─────────────┘       └─────────────────┘       └─────────────┘
      │                                                │
      │                                                │
      ▼                                                ▼
┌─────────────┐       ┌─────────────────┐       ┌─────────────┐
│ QuizAttempt │───────│     Quiz        │───────│  Question   │
└─────────────┘       └─────────────────┘       └─────────────┘
      │
      │
      ▼
┌─────────────┐       ┌─────────────────┐
│ ChatMessage │       │  Translation    │
└─────────────┘       └─────────────────┘
```

## Entities

### User

Represents a learner account with authentication and profile data.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Login email |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| name | VARCHAR(100) | | Display name |
| expertise_level | ENUM | DEFAULT 'beginner' | beginner/intermediate/expert |
| programming_experience | BOOLEAN | DEFAULT false | Has coding background |
| created_at | TIMESTAMP | DEFAULT NOW() | Account creation time |
| updated_at | TIMESTAMP | | Last profile update |
| email_verified | BOOLEAN | DEFAULT false | Email verification status |

**Validation Rules**:
- Email must be valid format (RFC 5322)
- Password must be >= 8 characters before hashing
- expertise_level must be one of: beginner, intermediate, expert

**Indexes**:
- `idx_user_email` on email (for login lookup)

---

### Chapter

Represents a textbook chapter with content variants for personalization.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| order | INTEGER | NOT NULL, UNIQUE | Display order (1-8) |
| title | VARCHAR(200) | NOT NULL | Chapter title |
| slug | VARCHAR(100) | UNIQUE, NOT NULL | URL-friendly identifier |
| content_beginner | TEXT | NOT NULL | Beginner-level content (MDX) |
| content_intermediate | TEXT | NOT NULL | Intermediate-level content |
| content_expert | TEXT | NOT NULL | Expert-level content |
| summary | TEXT | | Auto-generated summary |
| estimated_read_time | INTEGER | | Minutes to read |
| created_at | TIMESTAMP | DEFAULT NOW() | Creation time |
| updated_at | TIMESTAMP | | Last content update |

**Validation Rules**:
- Order must be between 1 and 8
- Slug must be lowercase alphanumeric with hyphens
- All three content variants required

**Indexes**:
- `idx_chapter_order` on order (for sequential access)
- `idx_chapter_slug` on slug (for URL routing)

---

### UserProgress

Tracks reading progress per user per chapter.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| user_id | UUID | FK -> User, NOT NULL | User reference |
| chapter_id | UUID | FK -> Chapter, NOT NULL | Chapter reference |
| completed | BOOLEAN | DEFAULT false | Finished reading |
| last_position | INTEGER | DEFAULT 0 | Scroll position (%) |
| time_spent | INTEGER | DEFAULT 0 | Seconds spent reading |
| started_at | TIMESTAMP | | First view time |
| completed_at | TIMESTAMP | | Completion time |

**Constraints**:
- UNIQUE(user_id, chapter_id) - one progress record per user per chapter

**Indexes**:
- `idx_progress_user` on user_id (for user's progress list)

---

### Quiz

Represents a quiz for a chapter with multiple questions.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| chapter_id | UUID | FK -> Chapter, NOT NULL | Associated chapter |
| title | VARCHAR(200) | NOT NULL | Quiz title |
| question_count | INTEGER | DEFAULT 5 | Questions shown per attempt |
| created_at | TIMESTAMP | DEFAULT NOW() | Creation time |

**Validation Rules**:
- question_count must be between 5 and 10

---

### Question

Individual quiz question with multiple choice options.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| quiz_id | UUID | FK -> Quiz, NOT NULL | Associated quiz |
| question_text | TEXT | NOT NULL | The question |
| option_a | VARCHAR(500) | NOT NULL | First option |
| option_b | VARCHAR(500) | NOT NULL | Second option |
| option_c | VARCHAR(500) | | Third option (optional) |
| option_d | VARCHAR(500) | | Fourth option (optional) |
| correct_answer | CHAR(1) | NOT NULL | a/b/c/d |
| explanation | TEXT | | Why answer is correct |
| order | INTEGER | | Display order in quiz |

**Validation Rules**:
- correct_answer must be one of: a, b, c, d
- At least options a and b required

---

### QuizAttempt

Records user's quiz attempt and score.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| user_id | UUID | FK -> User, NOT NULL | User taking quiz |
| quiz_id | UUID | FK -> Quiz, NOT NULL | Quiz attempted |
| score | INTEGER | NOT NULL | Correct answers count |
| total_questions | INTEGER | NOT NULL | Questions in attempt |
| answers | JSONB | NOT NULL | User's answers {q_id: answer} |
| started_at | TIMESTAMP | DEFAULT NOW() | Attempt start time |
| completed_at | TIMESTAMP | | Attempt completion time |

**Indexes**:
- `idx_attempt_user` on user_id (for user's quiz history)

---

### ChatMessage

Stores chatbot conversation history.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| user_id | UUID | FK -> User, NOT NULL | User asking question |
| chapter_id | UUID | FK -> Chapter | Context chapter (optional) |
| query | TEXT | NOT NULL | User's question |
| response | TEXT | NOT NULL | Chatbot's answer |
| citations | JSONB | | Source references [{chapter, section}] |
| is_grounded | BOOLEAN | DEFAULT true | Answer from book content |
| created_at | TIMESTAMP | DEFAULT NOW() | Message time |

**Indexes**:
- `idx_chat_user` on user_id (for conversation history)
- `idx_chat_chapter` on chapter_id (for chapter-specific history)

---

### Translation

Cached translations of chapter content.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto-generated | Unique identifier |
| chapter_id | UUID | FK -> Chapter, NOT NULL | Translated chapter |
| language | VARCHAR(5) | NOT NULL | Language code (e.g., 'ur') |
| content_hash | VARCHAR(64) | NOT NULL | SHA-256 of source content |
| translated_content | TEXT | NOT NULL | Translated text |
| expertise_level | ENUM | NOT NULL | Which variant was translated |
| created_at | TIMESTAMP | DEFAULT NOW() | Translation time |

**Constraints**:
- UNIQUE(chapter_id, language, expertise_level) - one translation per variant

**Indexes**:
- `idx_translation_chapter_lang` on (chapter_id, language)

---

## Vector Store (Qdrant)

### Collection: `chapter_chunks`

Stores embedded text chunks for RAG retrieval.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Chunk identifier |
| vector | FLOAT[384] | MiniLM embedding (384 dimensions) |
| payload.chapter_id | UUID | Source chapter |
| payload.chapter_title | STRING | Chapter title |
| payload.section_title | STRING | Section heading |
| payload.content | STRING | Original text chunk |
| payload.position | INTEGER | Chunk order in chapter |
| payload.expertise_level | STRING | beginner/intermediate/expert |

**Indexing Strategy**:
- Distance metric: Cosine similarity
- HNSW index for fast retrieval
- Filter by chapter_id or expertise_level

---

## State Transitions

### User Registration Flow
```
New User → [signup] → Unverified → [verify email] → Active
```

### Reading Progress States
```
Not Started → [open chapter] → In Progress → [scroll to end] → Completed
```

### Quiz Attempt States
```
Not Attempted → [start quiz] → In Progress → [submit] → Completed (with score)
```

---

## Migration Notes

1. Run migrations in order: User → Chapter → Quiz → Question → Progress → Attempt → Chat → Translation
2. Seed chapters after Chapter table created
3. Generate and index embeddings after chapter content seeded
4. Pre-generate translations after chapters seeded
