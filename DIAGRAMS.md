# Database Schema Visualization

## Tables Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         BOOKS TABLE                          │
├──────────────────────┬──────────────────────────────────────┤
│ Field                │ Type / Constraint                     │
├──────────────────────┼──────────────────────────────────────┤
│ id                   │ UUID (PK)                            │
│ title                │ TEXT (NOT NULL)                       │
│ notes_on_outline_    │ TEXT                                  │
│   before             │                                       │
│ outline              │ TEXT                                  │
│ notes_on_outline_    │ TEXT                                  │
│   after              │                                       │
│ status_outline_      │ TEXT (yes/no/no_notes_needed)        │
│   notes              │                                       │
│ chapter_notes_       │ TEXT (yes/no/no_notes_needed)        │
│   status             │                                       │
│ final_review_notes_  │ TEXT (yes/no/no_notes_needed)        │
│   status             │                                       │
│ book_output_status   │ TEXT (default: 'pending')            │
│ final_output_path    │ TEXT                                  │
│ created_at           │ TIMESTAMP (auto)                      │
│ updated_at           │ TIMESTAMP (auto)                      │
└──────────────────────┴──────────────────────────────────────┘
                              │
                              │ 1:N relationship
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       CHAPTERS TABLE                         │
├──────────────────────┬──────────────────────────────────────┤
│ Field                │ Type / Constraint                     │
├──────────────────────┼──────────────────────────────────────┤
│ id                   │ UUID (PK)                            │
│ book_id              │ UUID (FK → books.id)                 │
│ chapter_number       │ INTEGER (NOT NULL)                    │
│ chapter_title        │ TEXT (NOT NULL)                       │
│ chapter_content      │ TEXT                                  │
│ chapter_summary      │ TEXT (for context chaining)          │
│ chapter_notes        │ TEXT                                  │
│ status               │ TEXT (default: 'pending')            │
│ created_at           │ TIMESTAMP (auto)                      │
│ updated_at           │ TIMESTAMP (auto)                      │
├──────────────────────┴──────────────────────────────────────┤
│ UNIQUE(book_id, chapter_number)                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ N:1 relationship
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    WORKFLOW_LOGS TABLE                       │
├──────────────────────┬──────────────────────────────────────┤
│ Field                │ Type / Constraint                     │
├──────────────────────┼──────────────────────────────────────┤
│ id                   │ UUID (PK)                            │
│ book_id              │ UUID (FK → books.id)                 │
│ stage                │ TEXT (NOT NULL)                       │
│ message              │ TEXT (NOT NULL)                       │
│ log_type             │ TEXT (info/warning/error)            │
│ created_at           │ TIMESTAMP (auto)                      │
└──────────────────────┴──────────────────────────────────────┘
```

## Workflow State Diagram

```
START
  │
  ▼
┌────────────────────┐
│  Create Book       │ ← User provides: title, notes_on_outline_before
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Generate Outline   │ ← AI generates outline from notes
└─────────┬──────────┘
          │
          ▼
     ╔════════════════════╗
     ║ status_outline_    ║
     ║      notes         ║
     ╚═══════┬════════════╝
             │
    ┌────────┼────────┐
    │        │        │
    ▼        ▼        ▼
┌──────┐ ┌────────┐ ┌──────┐
│ 'yes'│ │  'no'  │ │'no_  │
│      │ │  or    │ │notes │
│      │ │ empty  │ │need' │
└───┬──┘ └───┬────┘ └──┬───┘
    │        │          │
    ▼        ▼          │
 ┌─────────────┐       │
 │Wait for     │       │
 │notes_on_    │       │
 │outline_after│       │
 └──────┬──────┘       │
        │              │
        ▼              │
 ┌─────────────┐       │
 │Regenerate   │       │
 │Outline      │       │
 └──────┬──────┘       │
        │              │
   ┌────┘              │
   │     PAUSE         │
   │   WORKFLOW        │
   │                   │
   └───────────────────┤
                       │
                       ▼
           ┌────────────────────┐
           │ Parse Chapters     │
           │ from Outline       │
           └─────────┬──────────┘
                     │
                     ▼
           ┌────────────────────┐
           │ For Each Chapter:  │
           └─────────┬──────────┘
                     │
                     ▼
        ╔═══════════════════════╗
        ║  chapter_notes_       ║
        ║      status           ║
        ╚═══════┬═══════════════╝
                │
       ┌────────┼────────┐
       │        │        │
       ▼        ▼        ▼
   ┌──────┐ ┌────────┐ ┌──────┐
   │'yes' │ │  'no'  │ │'no_  │
   │      │ │  or    │ │notes │
   │      │ │ empty  │ │need' │
   └───┬──┘ └───┬────┘ └──┬───┘
       │        │          │
       ▼        ▼          │
    ┌──────────────┐       │
    │Wait for      │       │
    │chapter_notes │       │
    └──────┬───────┘       │
           │               │
           ▼               │
    ┌──────────────┐       │
    │Get summaries │◄──────┘
    │of previous   │
    │chapters      │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │Generate      │
    │Chapter N     │
    │with context  │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │Generate      │
    │Summary of    │
    │Chapter N     │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │Save Chapter  │
    │and Summary   │
    └──────┬───────┘
           │
           ▼
     ┌────────────┐
     │ More       │ YES ─┐
     │ Chapters?  │      │
     └────┬───────┘      │
          │ NO           │
          │              │
          │   ◄──────────┘
          │
          ▼
    ╔════════════════════╗
    ║ final_review_      ║
    ║ notes_status       ║
    ╚═══════┬════════════╝
            │
   ┌────────┼────────┐
   │        │        │
   ▼        ▼        ▼
┌──────┐ ┌────────┐ ┌──────┐
│'yes' │ │  'no'  │ │'no_  │
│  or  │ │  or    │ │notes │
│'no_  │ │ empty  │ │need' │
│notes'│ │        │ │      │
└───┬──┘ └───┬────┘ └──┬───┘
    │        │          │
    │        ▼          │
    │     PAUSE         │
    │    WORKFLOW       │
    │                   │
    └────────┬──────────┘
             │
             ▼
    ┌────────────────┐
    │ Compile Book   │
    │ - DOCX         │
    │ - TXT          │
    └────────┬───────┘
             │
             ▼
    ┌────────────────┐
    │ Send           │
    │ Notifications  │
    └────────┬───────┘
             │
             ▼
           END
```

## Context Chaining Flow

```
Chapter 1
    │
    ▼
┌──────────────┐
│ Generate     │
│ Chapter 1    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Summarize    │
│ Chapter 1    │
└──────┬───────┘
       │
       ▼
   [Summary 1]
       │
       │
Chapter 2
       │
       ▼
┌──────────────┐
│ Fetch:       │
│ Summary 1    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Generate     │
│ Chapter 2    │
│ with context │
│ from S1      │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Summarize    │
│ Chapter 2    │
└──────┬───────┘
       │
       ▼
   [Summary 2]
       │
       │
Chapter 3
       │
       ▼
┌──────────────┐
│ Fetch:       │
│ Summary 1    │
│ Summary 2    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Generate     │
│ Chapter 3    │
│ with context │
│ from S1, S2  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Summarize    │
│ Chapter 3    │
└──────┬───────┘
       │
       ▼
   [Summary 3]
       │
      ...
       │
Chapter N
       │
       ▼
┌──────────────┐
│ Fetch ALL    │
│ Summaries    │
│ S1...S(N-1)  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Generate     │
│ Chapter N    │
│ with FULL    │
│ context      │
└──────────────┘
```

## Module Dependencies

```
                    ┌──────────────┐
                    │   .env file  │
                    └──────┬───────┘
                           │
                           ▼
                    ┌──────────────┐
                    │  config.py   │
                    └──────┬───────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
  ┌────────────┐    ┌────────────┐   ┌────────────┐
  │database.py │    │ai_service  │   │notifications│
  │            │    │    .py     │   │    .py     │
  └─────┬──────┘    └─────┬──────┘   └─────┬──────┘
        │                 │                 │
        └────────┬────────┴────────┬────────┘
                 │                 │
                 ▼                 ▼
          ┌─────────────┐   ┌─────────────┐
          │  outline_   │   │  chapter_   │
          │ generator.py│   │generator.py │
          └──────┬──────┘   └──────┬──────┘
                 │                 │
                 └────────┬────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │    book_    │
                   │ compiler.py │
                   └──────┬──────┘
                          │
                          ▼
                   ┌─────────────┐
                   │   main.py   │
                   │ (orchestrator)
                   └──────┬──────┘
                          │
              ┌───────────┼───────────┐
              │                       │
              ▼                       ▼
       ┌─────────────┐        ┌─────────────┐
       │  CLI Usage  │        │   input_    │
       │             │        │processor.py │
       └─────────────┘        └─────────────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │ example_input │
                              │    .csv       │
                              └───────────────┘
```

## Data Flow Example

```
INPUT: CSV File
┌─────────────────────────────────────────────────┐
│ title          | notes_on_outline_before        │
│ "My Book"      | "Create outline with..."       │
└─────────────────────────────────────────────────┘
                    │
                    ▼
            input_processor.py
                    │
                    ▼
            ┌───────────────┐
            │   Supabase    │
            │  books table  │
            └───────┬───────┘
                    │
                    ▼ (book_id)
            outline_generator.py
                    │
                    ▼ (outline text)
            ai_service.py (OpenAI)
                    │
                    ▼ (generated outline)
            ┌───────────────┐
            │  Update book  │
            │  with outline │
            └───────┬───────┘
                    │
                    ▼ (outline text)
            chapter_generator.py
                    │
                    ├─────► Parse chapters
                    │
                    └─────► For each chapter:
                               │
                               ├─► Get previous summaries
                               │       │
                               │       ▼
                               ├─► ai_service.py
                               │       │
                               │       ▼ (chapter content)
                               ├─► ai_service.py (summarize)
                               │       │
                               │       ▼ (summary)
                               └─► Save to chapters table
                                       │
                                       ▼
                            ┌──────────────────┐
                            │  All chapters    │
                            │    complete      │
                            └────────┬─────────┘
                                     │
                                     ▼
                            book_compiler.py
                                     │
                            ┌────────┴────────┐
                            │                 │
                            ▼                 ▼
                    ┌──────────────┐  ┌──────────────┐
                    │  Generate    │  │  Generate    │
                    │   .docx      │  │    .txt      │
                    └──────┬───────┘  └──────┬───────┘
                           │                 │
                           └────────┬────────┘
                                    │
                                    ▼
                          ┌──────────────────┐
                          │   output/        │
                          │   Book_Title.docx│
                          │   Book_Title.txt │
                          └──────────────────┘
```

## Notification Flow

```
                    ┌──────────────┐
                    │ Workflow     │
                    │ Event        │
                    └──────┬───────┘
                           │
                           ▼
                 ┌─────────────────┐
                 │ notifications.py│
                 └─────────┬───────┘
                           │
              ┌────────────┼────────────┐
              │                         │
              ▼                         ▼
       ┌─────────────┐          ┌─────────────┐
       │ Email via   │          │ MS Teams    │
       │    SMTP     │          │  Webhook    │
       └──────┬──────┘          └──────┬──────┘
              │                        │
              ▼                        ▼
       ┌─────────────┐          ┌─────────────┐
       │ Gmail/etc   │          │ Teams       │
       │             │          │ Channel     │
       └─────────────┘          └─────────────┘
              │                        │
              └────────────┬───────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │ Editor receives │
                  │  notification   │
                  └─────────────────┘
```

## File Output Structure

```
output/
├── Introduction_to_AI_20260117_143022.docx
│   ├── Title Page
│   │   └── Book Title
│   │   └── Generation Date
│   ├── Page Break
│   ├── Table of Contents
│   │   └── Chapter 1: ...
│   │   └── Chapter 2: ...
│   │   └── ...
│   ├── Page Break
│   ├── Chapter 1
│   │   ├── Heading
│   │   └── Content (paragraphs)
│   ├── Page Break
│   ├── Chapter 2
│   │   ├── Heading
│   │   └── Content
│   └── ...
│
└── Introduction_to_AI_20260117_143022.txt
    ├── Title Section (formatted)
    ├── TOC
    ├── Chapter 1 (plain text)
    ├── Chapter 2
    └── ...
```

This visualization should help understand the complete system architecture!
