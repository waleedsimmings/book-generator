"""
Database Schema Setup Script for Supabase
Run this SQL in your Supabase SQL Editor to create all necessary tables
"""

SQL_SCHEMA = """
-- Books table: stores main book information
CREATE TABLE IF NOT EXISTS books (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    notes_on_outline_before TEXT,
    outline TEXT,
    notes_on_outline_after TEXT,
    status_outline_notes TEXT CHECK (status_outline_notes IN ('yes', 'no', 'no_notes_needed')),
    chapter_notes_status TEXT CHECK (chapter_notes_status IN ('yes', 'no', 'no_notes_needed')),
    final_review_notes_status TEXT CHECK (final_review_notes_status IN ('yes', 'no', 'no_notes_needed')),
    book_output_status TEXT DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    final_output_path TEXT
);

-- Chapters table: stores individual chapters
CREATE TABLE IF NOT EXISTS chapters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    book_id UUID REFERENCES books(id) ON DELETE CASCADE,
    chapter_number INTEGER NOT NULL,
    chapter_title TEXT NOT NULL,
    chapter_content TEXT,
    chapter_summary TEXT,
    chapter_notes TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(book_id, chapter_number)
);

-- Logs table: stores workflow logs and notifications
CREATE TABLE IF NOT EXISTS workflow_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    book_id UUID REFERENCES books(id) ON DELETE CASCADE,
    stage TEXT NOT NULL,
    message TEXT NOT NULL,
    log_type TEXT DEFAULT 'info',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_chapters_book_id ON chapters(book_id);
CREATE INDEX IF NOT EXISTS idx_chapters_book_chapter ON chapters(book_id, chapter_number);
CREATE INDEX IF NOT EXISTS idx_logs_book_id ON workflow_logs(book_id);
CREATE INDEX IF NOT EXISTS idx_books_status ON books(book_output_status);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
DROP TRIGGER IF EXISTS update_books_updated_at ON books;
CREATE TRIGGER update_books_updated_at
    BEFORE UPDATE ON books
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_chapters_updated_at ON chapters;
CREATE TRIGGER update_chapters_updated_at
    BEFORE UPDATE ON chapters
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
"""

if __name__ == "__main__":
    print("=== Supabase Database Schema ===")
    print("\nCopy and execute the following SQL in your Supabase SQL Editor:\n")
    print(SQL_SCHEMA)
    print("\n=== Schema Description ===")
    print("\n1. books table: Main book records with status tracking")
    print("2. chapters table: Individual chapters with summaries for context chaining")
    print("3. workflow_logs table: Audit trail and notification tracking")
    print("\n=== Next Steps ===")
    print("1. Go to your Supabase project dashboard")
    print("2. Click on 'SQL Editor' in the left sidebar")
    print("3. Create a new query and paste the SQL above")
    print("4. Run the query to create all tables")
