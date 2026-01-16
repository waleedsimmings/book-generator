"""
Main Orchestrator - Coordinates the entire book generation workflow
"""
import sys
from database import DatabaseManager
from outline_generator import OutlineGenerator
from chapter_generator import ChapterGenerator
from book_compiler import BookCompiler
from notifications import NotificationManager
from config import Config

class BookGenerationOrchestrator:
    """Main orchestrator for the book generation workflow"""
    
    def __init__(self):
        # Validate configuration
        Config.validate()
        
        self.db = DatabaseManager()
        self.outline_gen = OutlineGenerator()
        self.chapter_gen = ChapterGenerator()
        self.compiler = BookCompiler()
        self.notifier = NotificationManager()
    
    def create_book_project(self, title: str, notes_on_outline_before: str = None) -> str:
        """
        Create a new book project
        
        Returns:
            book_id
        """
        print(f"\n🚀 Creating new book project: {title}")
        
        book = self.db.create_book(title, notes_on_outline_before)
        book_id = book['id']
        
        self.db.create_log(book_id, 'initialization', f'Book project created: {title}', 'info')
        
        print(f"✅ Book project created with ID: {book_id}\n")
        
        return book_id
    
    def run_workflow(self, book_id: str, auto_mode: bool = False) -> None:
        """
        Run the complete workflow for a book
        
        Args:
            book_id: Book ID to process
            auto_mode: If True, runs continuously until completion or pause.
                      If False, runs one stage at a time.
        """
        print(f"\n{'='*80}")
        print(f"STARTING BOOK GENERATION WORKFLOW")
        print(f"{'='*80}\n")
        
        book = self.db.get_book(book_id)
        if not book:
            print(f"❌ Error: Book with ID {book_id} not found")
            return
        
        print(f"Book: {book['title']}")
        print(f"Book ID: {book_id}\n")
        
        # Stage 1: Outline Generation
        print(f"\n{'─'*80}")
        print("STAGE 1: OUTLINE GENERATION")
        print(f"{'─'*80}\n")
        
        outline_result = self.outline_gen.process_outline_stage(book_id)
        print(f"Status: {outline_result['status']}")
        print(f"Message: {outline_result['message']}")
        
        if outline_result['status'] in ['paused', 'waiting', 'error']:
            print(f"\n⏸️  Workflow paused at outline stage")
            return
        
        # Check if can proceed to chapters
        if not self.outline_gen.can_proceed_to_chapters(book_id):
            print(f"\n⏸️  Cannot proceed to chapters. Outline not approved.")
            return
        
        # Stage 2: Chapter Generation
        print(f"\n{'─'*80}")
        print("STAGE 2: CHAPTER GENERATION")
        print(f"{'─'*80}\n")
        
        chapters_result = self.chapter_gen.process_all_chapters(book_id)
        print(f"Status: {chapters_result['status']}")
        print(f"Message: {chapters_result['message']}")
        
        if chapters_result['status'] in ['paused', 'waiting', 'error']:
            print(f"\n⏸️  Workflow paused at chapter generation stage")
            return
        
        # Check if can proceed to compilation
        if not self.chapter_gen.can_proceed_to_compilation(book_id):
            print(f"\n⏸️  Cannot proceed to compilation. Chapters not complete.")
            return
        
        # Stage 3: Final Compilation
        print(f"\n{'─'*80}")
        print("STAGE 3: FINAL COMPILATION")
        print(f"{'─'*80}\n")
        
        compile_result = self.compiler.compile_book(book_id)
        print(f"Status: {compile_result['status']}")
        print(f"Message: {compile_result['message']}")
        
        if compile_result['status'] == 'success':
            print(f"\n{'='*80}")
            print(f"🎉 WORKFLOW COMPLETED SUCCESSFULLY!")
            print(f"{'='*80}\n")
            print(f"Output files:")
            print(f"  📄 DOCX: {compile_result.get('docx_path')}")
            print(f"  📄 TXT: {compile_result.get('txt_path')}")
        else:
            print(f"\n⏸️  Workflow paused at compilation stage")
    
    def get_status(self, book_id: str) -> dict:
        """Get current status of a book project"""
        book = self.db.get_book(book_id)
        
        if not book:
            return {'error': 'Book not found'}
        
        chapters = self.db.get_all_chapters(book_id)
        
        status = {
            'book_id': book_id,
            'title': book['title'],
            'outline_status': 'Complete' if book.get('outline') else 'Pending',
            'outline_notes_status': book.get('status_outline_notes'),
            'total_chapters': len(chapters),
            'completed_chapters': sum(1 for ch in chapters if ch.get('chapter_content')),
            'chapter_notes_status': book.get('chapter_notes_status'),
            'final_review_status': book.get('final_review_notes_status'),
            'output_status': book.get('book_output_status'),
            'output_path': book.get('final_output_path')
        }
        
        return status
    
    def print_status(self, book_id: str) -> None:
        """Print formatted status of a book project"""
        status = self.get_status(book_id)
        
        if 'error' in status:
            print(f"❌ {status['error']}")
            return
        
        print(f"\n{'='*80}")
        print(f"BOOK PROJECT STATUS")
        print(f"{'='*80}\n")
        print(f"Title: {status['title']}")
        print(f"Book ID: {status['book_id']}")
        print(f"\nOutline Status: {status['outline_status']}")
        print(f"Outline Notes Status: {status['outline_notes_status']}")
        print(f"\nChapters: {status['completed_chapters']}/{status['total_chapters']} completed")
        print(f"Chapter Notes Status: {status['chapter_notes_status']}")
        print(f"\nFinal Review Status: {status['final_review_status']}")
        print(f"Output Status: {status['output_status']}")
        if status['output_path']:
            print(f"Output Path: {status['output_path']}")
        print(f"{'='*80}\n")


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py create <title> [notes]")
        print("  python main.py run <book_id>")
        print("  python main.py status <book_id>")
        return
    
    command = sys.argv[1]
    
    orchestrator = BookGenerationOrchestrator()
    
    if command == 'create':
        if len(sys.argv) < 3:
            print("Error: Title required")
            return
        
        title = sys.argv[2]
        notes = sys.argv[3] if len(sys.argv) > 3 else None
        
        book_id = orchestrator.create_book_project(title, notes)
        print(f"Book ID: {book_id}")
        print(f"\nNext steps:")
        print(f"1. Run: python main.py run {book_id}")
    
    elif command == 'run':
        if len(sys.argv) < 3:
            print("Error: Book ID required")
            return
        
        book_id = sys.argv[2]
        orchestrator.run_workflow(book_id)
    
    elif command == 'status':
        if len(sys.argv) < 3:
            print("Error: Book ID required")
            return
        
        book_id = sys.argv[2]
        orchestrator.print_status(book_id)
    
    else:
        print(f"Unknown command: {command}")


if __name__ == '__main__':
    main()
