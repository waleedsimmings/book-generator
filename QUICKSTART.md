# Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Setup Supabase
1. Go to [supabase.com](https://supabase.com) and create account
2. Create new project
3. Run this to get the SQL schema:
```bash
python database_schema.py
```
4. Copy the SQL output and paste in Supabase SQL Editor
5. Execute the SQL to create tables

### Step 3: Configure Credentials
1. Copy `env_template.txt` to create `.env` file
2. Add your credentials:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
OPENAI_API_KEY=sk-your-key
```

### Step 4: Test the System
```bash
# Create a test book
python main.py create "My First Book" "Create a simple outline with 3 chapters about Python programming"

# This will output a book_id, copy it

# Run the workflow
python main.py run <book_id>
```

## 📝 Important Notes

The system uses **gating logic** at each stage. For a fully automated run:

1. **Before generating**: Provide `notes_on_outline_before`
2. **For automatic approval**: Set these fields in Supabase:
   - `status_outline_notes` = 'no_notes_needed'
   - `chapter_notes_status` = 'no_notes_needed'
   - `final_review_notes_status` = 'no_notes_needed'

## 🎯 Using the CSV Input (Easiest Way)

Use the provided `example_input.csv`:

```csv
title,notes_on_outline_before,status_outline_notes,chapter_notes_status,final_review_notes_status
"Introduction to Machine Learning","Create a comprehensive outline covering basics, algorithms, and practical applications. Target audience: beginners with basic programming knowledge.",no_notes_needed,no_notes_needed,no_notes_needed
```

Run:
```bash
python input_processor.py example_input.csv
```

This will automatically:
1. Create book project
2. Generate outline
3. Generate all chapters
4. Compile final book
5. Save to `output/` folder

## 📊 View Results

Check the `output/` folder for your generated books:
- `.docx` - Microsoft Word format (professional formatting)
- `.txt` - Plain text format

## 🔍 Database Structure

You can view all data in Supabase:

**books table**: Main book info and status fields
**chapters table**: Individual chapters with content and summaries
**workflow_logs table**: Complete audit trail

## 💡 Pro Tips

1. **Start Small**: Test with a book about simple topics first
2. **Monitor Progress**: Use `python main.py status <book_id>`
3. **Check Logs**: View `workflow_logs` table in Supabase for detailed tracking
4. **Notifications**: Configure email/Teams for automatic alerts

## ⚠️ Common Issues

**"Missing required environment variables"**
→ Check your `.env` file has SUPABASE_URL, SUPABASE_KEY, and OPENAI_API_KEY

**"Workflow paused"**
→ Check the status fields in Supabase books table. Set to 'no_notes_needed' to proceed

**"No chapters found"**
→ Ensure outline is approved first (status_outline_notes = 'no_notes_needed')

## 📧 Need Help?

Check the full `README.md` for detailed documentation.
