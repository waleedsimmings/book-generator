"""
Input File Processor - Reads book requests from CSV/Excel files
"""
import pandas as pd
from typing import List, Dict
from database import DatabaseManager
from main import BookGenerationOrchestrator

class InputProcessor:
    """Processes input files (CSV/Excel) to create book projects"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.orchestrator = BookGenerationOrchestrator()
    
    def read_input_file(self, file_path: str) -> List[Dict]:
        """
        Read input file (CSV or Excel) and return list of book requests
        
        Expected columns:
        - title (required)
        - notes_on_outline_before (optional)
        - status_outline_notes (optional)
        - notes_on_outline_after (optional)
        - chapter_notes_status (optional)
        - final_review_notes_status (optional)
        
        Returns:
            List of book request dictionaries
        """
        # Determine file type and read
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_path)
        else:
            raise ValueError("Unsupported file format. Use CSV or Excel files.")
        
        # Convert to list of dicts
        books = df.to_dict('records')
        
        # Clean up NaN values
        for book in books:
            for key, value in book.items():
                if pd.isna(value):
                    book[key] = None
        
        return books
    
    def process_input_file(self, file_path: str) -> None:
        """
        Process input file and create book projects
        """
        print(f"\n📁 Processing input file: {file_path}")
        
        books = self.read_input_file(file_path)
        
        print(f"Found {len(books)} book request(s)\n")
        
        for idx, book_data in enumerate(books, 1):
            title = book_data.get('title')
            
            if not title:
                print(f"⚠️  Skipping row {idx}: No title provided")
                continue
            
            print(f"\n{'='*80}")
            print(f"Processing Book {idx}/{len(books)}: {title}")
            print(f"{'='*80}")
            
            # Create book project
            notes_before = book_data.get('notes_on_outline_before')
            book_id = self.orchestrator.create_book_project(title, notes_before)
            
            # Update additional fields if provided
            updates = {}
            
            if book_data.get('status_outline_notes'):
                updates['status_outline_notes'] = book_data['status_outline_notes']
            
            if book_data.get('notes_on_outline_after'):
                updates['notes_on_outline_after'] = book_data['notes_on_outline_after']
            
            if book_data.get('chapter_notes_status'):
                updates['chapter_notes_status'] = book_data['chapter_notes_status']
            
            if book_data.get('final_review_notes_status'):
                updates['final_review_notes_status'] = book_data['final_review_notes_status']
            
            if updates:
                self.db.update_book(book_id, updates)
            
            # Run workflow
            self.orchestrator.run_workflow(book_id)


def main():
    """Main entry point for input processor"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python input_processor.py <input_file.csv|input_file.xlsx>")
        return
    
    file_path = sys.argv[1]
    
    processor = InputProcessor()
    processor.process_input_file(file_path)


if __name__ == '__main__':
    main()
