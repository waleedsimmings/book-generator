"""
Database Manager - Handles all Supabase database operations
"""
from supabase import create_client, Client
from datetime import datetime
from typing import Dict, List, Optional
from config import Config

class DatabaseManager:
    """Manages all database operations with Supabase"""
    
    def __init__(self):
        self.client: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
    
    # ==================== BOOK OPERATIONS ====================
    
    def create_book(self, title: str, notes_on_outline_before: str = None) -> Dict:
        """Create a new book record"""
        data = {
            'title': title,
            'notes_on_outline_before': notes_on_outline_before,
            'book_output_status': 'pending'
        }
        result = self.client.table('books').insert(data).execute()
        return result.data[0] if result.data else None
    
    def get_book(self, book_id: str) -> Dict:
        """Get book by ID"""
        result = self.client.table('books').select('*').eq('id', book_id).execute()
        return result.data[0] if result.data else None
    
    def update_book(self, book_id: str, updates: Dict) -> Dict:
        """Update book record"""
        result = self.client.table('books').update(updates).eq('id', book_id).execute()
        return result.data[0] if result.data else None
    
    def update_outline(self, book_id: str, outline: str) -> Dict:
        """Update book outline"""
        return self.update_book(book_id, {'outline': outline})
    
    def update_outline_status(self, book_id: str, status: str) -> Dict:
        """Update outline notes status"""
        return self.update_book(book_id, {'status_outline_notes': status})
    
    def update_chapter_notes_status(self, book_id: str, status: str) -> Dict:
        """Update chapter notes status"""
        return self.update_book(book_id, {'chapter_notes_status': status})
    
    def update_final_review_status(self, book_id: str, status: str) -> Dict:
        """Update final review status"""
        return self.update_book(book_id, {'final_review_notes_status': status})
    
    def update_book_output_status(self, book_id: str, status: str, output_path: str = None) -> Dict:
        """Update book output status"""
        updates = {'book_output_status': status}
        if output_path:
            updates['final_output_path'] = output_path
        return self.update_book(book_id, updates)
    
    # ==================== CHAPTER OPERATIONS ====================
    
    def create_chapter(self, book_id: str, chapter_number: int, chapter_title: str) -> Dict:
        """Create a new chapter record"""
        data = {
            'book_id': book_id,
            'chapter_number': chapter_number,
            'chapter_title': chapter_title,
            'status': 'pending'
        }
        result = self.client.table('chapters').insert(data).execute()
        return result.data[0] if result.data else None
    
    def get_chapter(self, book_id: str, chapter_number: int) -> Dict:
        """Get specific chapter"""
        result = self.client.table('chapters').select('*').eq('book_id', book_id).eq('chapter_number', chapter_number).execute()
        return result.data[0] if result.data else None
    
    def get_all_chapters(self, book_id: str) -> List[Dict]:
        """Get all chapters for a book, ordered by chapter number"""
        result = self.client.table('chapters').select('*').eq('book_id', book_id).order('chapter_number').execute()
        return result.data if result.data else []
    
    def update_chapter(self, book_id: str, chapter_number: int, updates: Dict) -> Dict:
        """Update chapter record"""
        result = self.client.table('chapters').update(updates).eq('book_id', book_id).eq('chapter_number', chapter_number).execute()
        return result.data[0] if result.data else None
    
    def update_chapter_content(self, book_id: str, chapter_number: int, content: str, summary: str = None) -> Dict:
        """Update chapter content and summary"""
        updates = {'chapter_content': content, 'status': 'completed'}
        if summary:
            updates['chapter_summary'] = summary
        return self.update_chapter(book_id, chapter_number, updates)
    
    def update_chapter_notes(self, book_id: str, chapter_number: int, notes: str) -> Dict:
        """Update chapter notes"""
        return self.update_chapter(book_id, chapter_number, {'chapter_notes': notes})
    
    def get_previous_chapter_summaries(self, book_id: str, up_to_chapter: int) -> List[Dict]:
        """Get summaries of all previous chapters for context"""
        result = self.client.table('chapters').select('chapter_number, chapter_title, chapter_summary').eq('book_id', book_id).lt('chapter_number', up_to_chapter).order('chapter_number').execute()
        return result.data if result.data else []
    
    # ==================== LOG OPERATIONS ====================
    
    def create_log(self, book_id: str, stage: str, message: str, log_type: str = 'info') -> Dict:
        """Create a workflow log entry"""
        data = {
            'book_id': book_id,
            'stage': stage,
            'message': message,
            'log_type': log_type
        }
        result = self.client.table('workflow_logs').insert(data).execute()
        return result.data[0] if result.data else None
    
    def get_logs(self, book_id: str) -> List[Dict]:
        """Get all logs for a book"""
        result = self.client.table('workflow_logs').select('*').eq('book_id', book_id).order('created_at', desc=True).execute()
        return result.data if result.data else []
