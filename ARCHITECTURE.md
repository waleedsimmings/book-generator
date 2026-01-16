# Architecture Documentation

## 🏗️ System Architecture

### Overview

The Automated Book Generation System follows a **modular, pipeline-based architecture** with clear separation of concerns. Each stage of the workflow is independent and can be run separately or as part of a complete pipeline.

```
┌─────────────┐
│   Input     │
│ (CSV/Excel) │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────┐
│     Database (Supabase PostgreSQL)      │
│  ┌───────────────────────────────────┐  │
│  │  books | chapters | workflow_logs │  │
│  └───────────────────────────────────┘  │
└────┬────────────────────────┬───────────┘
     │                        │
     ▼                        ▼
┌──────────────┐      ┌─────────────────┐
│   Outline    │──────▶│    Chapters     │
│  Generator   │      │   Generator     │
└──────────────┘      └────────┬────────┘
     │                         │
     │                         ▼
     │                ┌─────────────────┐
     │                │      Book       │
     └───────────────▶│    Compiler     │
                      └────────┬────────┘
                               │
                               ▼
                      ┌─────────────────┐
                      │  Output Files   │
                      │ (.docx / .txt)  │
                      └─────────────────┘
```

## 🔧 Core Components

### 1. Configuration Layer (`config.py`)

**Purpose**: Centralized configuration management

**Responsibilities**:
- Load environment variables
- Validate required settings
- Provide configuration to all modules

**Key Features**:
- Type-safe configuration access
- Validation on startup
- Feature flags (email enabled, Teams enabled)

### 2. Database Layer (`database.py`)

**Purpose**: Abstract all database operations

**Responsibilities**:
- CRUD operations for books, chapters, logs
- Complex queries (previous chapter summaries)
- Transaction management

**Design Pattern**: Repository Pattern
- Each entity (book, chapter, log) has dedicated methods
- Database implementation details hidden from business logic
- Easy to swap Supabase for another database

### 3. AI Service Layer (`ai_service.py`)

**Purpose**: Handle all LLM interactions

**Responsibilities**:
- Generate outlines from prompts
- Generate chapters with context
- Generate chapter summaries
- Parse structured data from LLM output

**Key Features**:
- **Context Management**: Passes previous chapter summaries to maintain consistency
- **Prompt Engineering**: Structured prompts for quality output
- **Error Handling**: Graceful degradation on API failures

### 4. Business Logic Layer

#### Outline Generator (`outline_generator.py`)

**Purpose**: Manage outline generation with feedback loop

**State Machine**:
```
                    ┌──────────────┐
                    │   No Notes   │
                    │    Before    │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   Generate   │
                    │   Outline    │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
        ┌───────────┤    Review    ├──────────┐
        │           └──────┬───────┘          │
        │                  │                  │
    ┌───▼───┐      ┌──────▼──────┐      ┌───▼────┐
    │  yes  │      │no_notes_need│      │   no   │
    │ (wait)│      │   (proceed) │      │ (pause)│
    └───┬───┘      └─────────────┘      └────────┘
        │
    ┌───▼──────┐
    │Add Notes │
    │Regenerate│
    └──────────┘
```

**Gating Logic**:
- ❌ **Block**: No `notes_on_outline_before` → Pause
- ⏳ **Wait**: `status_outline_notes = 'yes'` + no notes → Wait
- 🔄 **Regenerate**: `status_outline_notes = 'yes'` + notes exist → Regenerate
- ✅ **Proceed**: `status_outline_notes = 'no_notes_needed'` → Next stage

#### Chapter Generator (`chapter_generator.py`)

**Purpose**: Generate chapters sequentially with context chaining

**Context Chaining Algorithm**:
```python
for chapter_n in chapters:
    summaries = get_summaries(chapters[0:n-1])
    context = combine_summaries(summaries)
    chapter_content = generate_with_context(chapter_n, context)
    summary_n = summarize(chapter_content)
    save(chapter_content, summary_n)
```

**Key Features**:
1. **Sequential Processing**: Chapters generated in order
2. **Context Accumulation**: Each chapter gets more context
3. **Summary Compression**: Full chapters → concise summaries
4. **Feedback Loop**: Regenerate individual chapters with notes

**Gating Logic**:
- ❌ **Block**: `chapter_notes_status = 'no'` → Pause entire workflow
- ⏳ **Wait**: `chapter_notes_status = 'yes'` + chapter exists + no notes → Wait
- 🔄 **Regenerate**: Chapter has notes → Regenerate with feedback
- ✅ **Proceed**: `chapter_notes_status = 'no_notes_needed'` → Continue

#### Book Compiler (`book_compiler.py`)

**Purpose**: Compile chapters into final output formats

**Compilation Pipeline**:
```
Chapters → Validation → DOCX Generation → TXT Generation → Notification
```

**DOCX Features**:
- Professional title page
- Automatic table of contents
- Chapter headings
- Page breaks
- 1.5 line spacing

**Gating Logic**:
- ❌ **Block**: `final_review_notes_status = 'no'` or empty → Pause
- ✅ **Compile**: `final_review_notes_status = 'no_notes_needed'` or `'yes'` → Compile

### 5. Notification Layer (`notifications.py`)

**Purpose**: Alert stakeholders of workflow events

**Supported Channels**:
- Email (SMTP)
- MS Teams (Webhook)

**Event Types**:
- Outline ready for review
- Waiting for input
- Chapter completed
- All chapters complete
- Book compiled
- Errors

**Design Pattern**: Observer Pattern
- Business logic emits events
- Notification manager handles delivery
- Easy to add new channels (Slack, Discord, etc.)

### 6. Orchestration Layer (`main.py`)

**Purpose**: Coordinate entire workflow

**Workflow State Machine**:
```
Create Book → Generate Outline → Review → Generate Chapters → Review → Compile
     │              │             │            │             │         │
     └──────────────┴─────────────┴────────────┴─────────────┴─────────┘
                    (Any stage can pause and resume)
```

**Features**:
- **Resume Capability**: Can restart at any stage
- **Status Tracking**: View current state of any book
- **Error Recovery**: Graceful handling of failures

## 📊 Data Flow

### Create Book Flow
```
User Input → Create Book Record → Save to DB → Return book_id
```

### Outline Generation Flow
```
book_id → Fetch Book → Check Status → Call AI → Save Outline → Notify
```

### Chapter Generation Flow
```
book_id → Fetch Outline → Parse Chapters → For Each Chapter:
    → Fetch Previous Summaries → Build Context → Call AI
    → Generate Content → Generate Summary → Save → Notify
```

### Compilation Flow
```
book_id → Fetch All Chapters → Validate → Build DOCX → Build TXT
    → Save Files → Update DB → Notify
```

## 🔐 Security Considerations

1. **API Key Management**: Environment variables, never committed
2. **Database Access**: Supabase RLS (Row Level Security) ready
3. **Input Validation**: Sanitize all user inputs
4. **Rate Limiting**: Respect OpenAI API limits

## 📈 Scalability Considerations

### Current Architecture Limitations

1. **Sequential Processing**: One chapter at a time
2. **Synchronous**: Blocks during AI generation
3. **Single Instance**: No parallel book generation

### Scaling Strategies

#### Horizontal Scaling
```
┌─────────────┐
│   Queue     │  ← Books added to queue
│   (Redis)   │
└──────┬──────┘
       │
   ┌───┴────────────┬─────────────┐
   │                │             │
┌──▼───┐      ┌─────▼──┐    ┌─────▼──┐
│Worker│      │Worker 2│    │Worker 3│
│  1   │      │        │    │        │
└──────┘      └────────┘    └────────┘
```

Implementation:
- Use Celery + Redis for task queue
- Each worker processes one book
- Scale workers based on load

#### Parallel Chapter Generation
```
Chapter 1 ─┐
Chapter 2 ─┼─→ Process in parallel ─→ Sort ─→ Compile
Chapter 3 ─┘
```

Challenge: Later chapters need earlier chapter summaries
Solution:
- Generate first chapter
- Generate chapters 2-N in parallel
- Use placeholder summaries or generate summaries first

### Performance Optimizations

1. **Caching**:
   ```python
   # Cache chapter summaries
   redis.set(f"summary:{chapter_id}", summary, ex=3600)
   ```

2. **Batch API Calls**:
   ```python
   # Generate multiple summaries in one call
   summaries = ai.batch_generate_summaries(chapters)
   ```

3. **Streaming**:
   ```python
   # Stream chapter content as it's generated
   for chunk in ai.stream_chapter(...):
       yield chunk
   ```

## 🧪 Testing Strategy

### Unit Tests
```python
# Test individual components
test_outline_generator()
test_chapter_generator()
test_context_chaining()
```

### Integration Tests
```python
# Test workflow stages
test_outline_to_chapters()
test_chapters_to_compilation()
```

### End-to-End Tests
```python
# Test complete workflow
test_full_book_generation()
```

## 🔄 State Management

All state is stored in Supabase, enabling:

1. **Resume on Failure**: Restart workflow from any point
2. **Distributed Processing**: Multiple workers can coordinate
3. **Audit Trail**: Complete history in `workflow_logs`
4. **Manual Intervention**: Editors can modify database directly

## 🎯 Design Principles

1. **Modularity**: Each component is independent
2. **Single Responsibility**: One class, one job
3. **Dependency Injection**: Components don't create dependencies
4. **Database as Source of Truth**: All state in database
5. **Fail-Safe**: Graceful degradation on errors
6. **Observable**: Logs and notifications at every step

## 🚀 Future Enhancements

1. **Web Interface**: React frontend for visual workflow management
2. **Version Control**: Track changes to outlines and chapters
3. **Collaborative Editing**: Multiple editors on same book
4. **Template Library**: Reusable outline templates
5. **Analytics Dashboard**: Track generation metrics
6. **A/B Testing**: Compare different prompts/models
7. **Export Formats**: PDF, EPUB, Markdown
8. **Research Integration**: Automatic fact-checking and citations

---

This architecture is designed to be **production-ready** while remaining **simple to understand and modify**.
