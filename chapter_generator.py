"""
Chapter Generator Module - Handles chapter generation with context chaining
"""
from database import DatabaseManager
from ai_service import AIService
from notifications import NotificationManager
from typing import Dict, List

class ChapterGenerator:
    """Manages chapter generation with context from previous chapters"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.ai = AIService()
        self.notifier = NotificationManager()
    
    def initialize_chapters_from_outline(self, book_id: str) -> Dict[str, any]:
        """
        Parse outline and create chapter records in database
        
        Returns:
            Dict with status and chapter count
        """
        book = self.db.get_book(book_id)
        
        if not book:
            return {'status': 'error', 'message': 'Book not found'}
        
        outline = book.get('outline')
        if not outline:
            return {'status': 'error', 'message': 'No outline found'}
        
        # Check if chapters already initialized
        existing_chapters = self.db.get_all_chapters(book_id)
        if existing_chapters:
            return {
                'status': 'success',
                'message': 'Chapters already initialized',
                'chapter_count': len(existing_chapters)
            }
        
        try:
            # Parse outline to get chapter titles
            chapters = self.ai.parse_outline_chapters(outline)
            
            if not chapters:
                return {'status': 'error', 'message': 'Could not parse chapters from outline'}
            
            # Create chapter records
            for chapter in chapters:
                self.db.create_chapter(
                    book_id,
                    chapter['chapter_number'],
                    chapter['chapter_title']
                )
            
            self.db.create_log(book_id, 'chapters', f'Initialized {len(chapters)} chapters', 'info')
            
            return {
                'status': 'success',
                'message': f'Initialized {len(chapters)} chapters',
                'chapter_count': len(chapters)
            }
            
        except Exception as e:
            error_msg = str(e)
            self.db.create_log(book_id, 'chapters', f'Error initializing chapters: {error_msg}', 'error')
            return {'status': 'error', 'message': error_msg}
    
    def process_chapter(self, book_id: str, chapter_number: int) -> Dict[str, any]:
        """
        Process a single chapter with feedback loop logic
        
        Returns:
            Dict with status and message
        """
        book = self.db.get_book(book_id)
        chapter = self.db.get_chapter(book_id, chapter_number)
        
        if not book or not chapter:
            return {'status': 'error', 'message': 'Book or chapter not found'}
        
        # Check if chapter already has content
        if chapter.get('chapter_content'):
            return self._handle_existing_chapter(book, chapter)
        else:
            return self._generate_new_chapter(book, chapter)
    
    def _generate_new_chapter(self, book: Dict, chapter: Dict) -> Dict[str, any]:
        """Generate chapter for the first time"""
        book_id = book['id']
        title = book['title']
        outline = book['outline']
        chapter_number = chapter['chapter_number']
        chapter_title = chapter['chapter_title']
        
        try:
            print(f"\nGenerating Chapter {chapter_number}: {chapter_title}")
            self.db.create_log(book_id, 'chapters', f'Generating chapter {chapter_number}...', 'info')
            
            # Get context from previous chapters
            previous_summaries = self.db.get_previous_chapter_summaries(book_id, chapter_number)
            
            if previous_summaries:
                print(f"Using context from {len(previous_summaries)} previous chapter(s)")
            
            # Generate chapter content
            chapter_content = self.ai.generate_chapter(
                title=title,
                outline=outline,
                chapter_number=chapter_number,
                chapter_title=chapter_title,
                previous_summaries=previous_summaries
            )
            
            # Generate summary for future context
            print(f"Generating summary for Chapter {chapter_number}...")
            chapter_summary = self.ai.generate_chapter_summary(chapter_content, chapter_title)
            
            # Save to database
            self.db.update_chapter_content(book_id, chapter_number, chapter_content, chapter_summary)
            self.db.create_log(book_id, 'chapters', f'Chapter {chapter_number} generated successfully', 'info')
            
            print(f"Chapter {chapter_number} generated successfully!")
            print(f"Content length: {len(chapter_content)} characters")
            print(f"\nChapter Preview:\n{chapter_content[:300]}...\n")
            
            return {
                'status': 'success',
                'message': f'Chapter {chapter_number} generated successfully',
                'chapter_content': chapter_content
            }
            
        except Exception as e:
            error_msg = str(e)
            self.db.create_log(book_id, 'chapters', f'Error generating chapter {chapter_number}: {error_msg}', 'error')
            self.notifier.notify_error(title, book_id, error_msg)
            return {'status': 'error', 'message': error_msg}
    
    def _handle_existing_chapter(self, book: Dict, chapter: Dict) -> Dict[str, any]:
        """Handle chapter that already exists - check for feedback"""
        book_id = book['id']
        title = book['title']
        chapter_number = chapter['chapter_number']
        chapter_notes = chapter.get('chapter_notes')
        chapter_notes_status = book.get('chapter_notes_status')
        
        # Check if this chapter needs regeneration
        if chapter_notes and chapter_notes.strip():
            # Regenerate with notes
            try:
                print(f"\nRegenerating Chapter {chapter_number} with feedback...")
                self.db.create_log(book_id, 'chapters', f'Regenerating chapter {chapter_number} with feedback...', 'info')
                
                outline = book['outline']
                chapter_title = chapter['chapter_title']
                previous_summaries = self.db.get_previous_chapter_summaries(book_id, chapter_number)
                
                # Regenerate with notes
                new_content = self.ai.generate_chapter(
                    title=title,
                    outline=outline,
                    chapter_number=chapter_number,
                    chapter_title=chapter_title,
                    previous_summaries=previous_summaries,
                    chapter_notes=chapter_notes
                )
                
                # Generate new summary
                new_summary = self.ai.generate_chapter_summary(new_content, chapter_title)
                
                # Update and clear notes
                self.db.update_chapter(book_id, chapter_number, {
                    'chapter_content': new_content,
                    'chapter_summary': new_summary,
                    'chapter_notes': None  # Clear notes after processing
                })
                
                self.db.create_log(book_id, 'chapters', f'Chapter {chapter_number} regenerated with feedback', 'info')
                
                print(f"Chapter {chapter_number} regenerated successfully!")
                
                return {
                    'status': 'success',
                    'message': f'Chapter {chapter_number} regenerated with feedback',
                    'chapter_content': new_content
                }
                
            except Exception as e:
                error_msg = str(e)
                self.db.create_log(book_id, 'chapters', f'Error regenerating chapter {chapter_number}: {error_msg}', 'error')
                return {'status': 'error', 'message': error_msg}
        
        # Chapter already complete
        return {
            'status': 'completed',
            'message': f'Chapter {chapter_number} already complete'
        }
    
    def process_all_chapters(self, book_id: str) -> Dict[str, any]:
        """
        Process all chapters in sequence with feedback loop logic
        
        Returns:
            Dict with status and completion info
        """
        book = self.db.get_book(book_id)
        
        if not book:
            return {'status': 'error', 'message': 'Book not found'}
        
        title = book['title']
        chapter_notes_status = book.get('chapter_notes_status')
        
        # Initialize chapters from outline if not done
        init_result = self.initialize_chapters_from_outline(book_id)
        if init_result['status'] == 'error':
            return init_result
        
        # Get all chapters
        chapters = self.db.get_all_chapters(book_id)
        total_chapters = len(chapters)
        
        if total_chapters == 0:
            return {'status': 'error', 'message': 'No chapters found'}
        
        print(f"\nProcessing {total_chapters} chapters for: {title}")
        
        # Process each chapter
        for chapter in chapters:
            chapter_number = chapter['chapter_number']
            
            # Check chapter_notes_status before processing
            if chapter_notes_status == 'no' or not chapter_notes_status:
                # Paused
                self.db.create_log(book_id, 'chapters', 'Chapter generation paused by user', 'warning')
                self.notifier.notify_paused(title, book_id, 'Chapter notes status set to "no" or empty')
                return {
                    'status': 'paused',
                    'message': f'Chapter generation paused at chapter {chapter_number}'
                }
            
            elif chapter_notes_status == 'yes':
                # Check if this chapter has notes to process
                if chapter.get('chapter_content') and not chapter.get('chapter_notes'):
                    # Chapter exists but waiting for notes
                    self.db.create_log(book_id, 'chapters', f'Waiting for notes on chapter {chapter_number}', 'warning')
                    self.notifier.notify_waiting_for_chapter_notes(title, book_id, chapter_number)
                    return {
                        'status': 'waiting',
                        'message': f'Waiting for notes on chapter {chapter_number}'
                    }
            
            # Process the chapter
            result = self.process_chapter(book_id, chapter_number)
            
            if result['status'] == 'error':
                return result
            
            # Notify chapter completion
            self.notifier.notify_chapter_complete(title, book_id, chapter_number, total_chapters)
        
        # All chapters complete
        self.db.create_log(book_id, 'chapters', 'All chapters completed', 'info')
        self.notifier.notify_all_chapters_complete(title, book_id)
        
        print(f"\n✅ All {total_chapters} chapters completed!")
        
        return {
            'status': 'completed',
            'message': f'All {total_chapters} chapters completed successfully',
            'total_chapters': total_chapters
        }
    
    def can_proceed_to_compilation(self, book_id: str) -> bool:
        """Check if all chapters are complete and can proceed to compilation"""
        chapters = self.db.get_all_chapters(book_id)
        
        if not chapters:
            return False
        
        # All chapters must have content
        return all(chapter.get('chapter_content') for chapter in chapters)
