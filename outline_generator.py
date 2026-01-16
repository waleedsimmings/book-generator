"""
Outline Generator Module - Handles outline generation with feedback loop
"""
from database import DatabaseManager
from ai_service import AIService
from notifications import NotificationManager
from typing import Dict

class OutlineGenerator:
    """Manages the outline generation stage with feedback loop"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.ai = AIService()
        self.notifier = NotificationManager()
    
    def process_outline_stage(self, book_id: str) -> Dict[str, any]:
        """
        Process outline generation stage with feedback loop logic
        
        Returns:
            Dict with status and message
        """
        book = self.db.get_book(book_id)
        
        if not book:
            return {'status': 'error', 'message': 'Book not found'}
        
        # Check if outline already exists
        if book.get('outline'):
            return self._handle_existing_outline(book)
        else:
            return self._generate_new_outline(book)
    
    def _generate_new_outline(self, book: Dict) -> Dict[str, any]:
        """Generate outline for the first time"""
        title = book['title']
        notes_before = book.get('notes_on_outline_before')
        book_id = book['id']
        
        # Logic: Only generate outline if notes_on_outline_before exists
        if not notes_before:
            self.db.create_log(book_id, 'outline', 'Waiting for notes_on_outline_before', 'warning')
            self.notifier.notify_paused(title, book_id, 'Missing notes_on_outline_before')
            return {
                'status': 'paused',
                'message': 'Cannot generate outline without notes_on_outline_before'
            }
        
        try:
            print(f"Generating outline for: {title}")
            self.db.create_log(book_id, 'outline', 'Generating outline...', 'info')
            
            # Generate outline using AI
            outline = self.ai.generate_outline(title, notes_before=notes_before)
            
            # Save outline to database
            self.db.update_outline(book_id, outline)
            self.db.create_log(book_id, 'outline', 'Outline generated successfully', 'info')
            
            # Notify that outline is ready for review
            self.notifier.notify_outline_ready(title, book_id)
            
            print("Outline generated successfully!")
            print(f"\nOutline Preview:\n{outline[:500]}...\n")
            
            return {
                'status': 'success',
                'message': 'Outline generated and ready for review',
                'outline': outline
            }
            
        except Exception as e:
            error_msg = str(e)
            self.db.create_log(book_id, 'outline', f'Error generating outline: {error_msg}', 'error')
            self.notifier.notify_error(title, book_id, error_msg)
            return {'status': 'error', 'message': error_msg}
    
    def _handle_existing_outline(self, book: Dict) -> Dict[str, any]:
        """Handle outline that already exists - check for feedback"""
        title = book['title']
        book_id = book['id']
        outline = book['outline']
        status_outline_notes = book.get('status_outline_notes')
        notes_after = book.get('notes_on_outline_after')
        
        # Check status_outline_notes field
        if status_outline_notes == 'no_notes_needed':
            # Proceed to next stage
            self.db.create_log(book_id, 'outline', 'Outline approved, ready for chapter generation', 'info')
            return {
                'status': 'completed',
                'message': 'Outline approved, proceed to chapter generation',
                'outline': outline
            }
        
        elif status_outline_notes == 'yes':
            # Wait for notes
            if not notes_after:
                self.db.create_log(book_id, 'outline', 'Waiting for notes_on_outline_after', 'warning')
                self.notifier.notify_waiting_for_outline_notes(title, book_id)
                return {
                    'status': 'waiting',
                    'message': 'Waiting for notes_on_outline_after'
                }
            else:
                # Regenerate outline with feedback
                try:
                    print(f"Regenerating outline with feedback for: {title}")
                    self.db.create_log(book_id, 'outline', 'Regenerating outline with feedback...', 'info')
                    
                    notes_before = book.get('notes_on_outline_before')
                    new_outline = self.ai.generate_outline(title, notes_before=notes_before, notes_after=notes_after)
                    
                    # Update outline and reset status
                    self.db.update_book(book_id, {
                        'outline': new_outline,
                        'notes_on_outline_after': None,  # Clear the notes
                        'status_outline_notes': None  # Reset for re-review
                    })
                    
                    self.db.create_log(book_id, 'outline', 'Outline regenerated with feedback', 'info')
                    self.notifier.notify_outline_ready(title, book_id)
                    
                    print("Outline regenerated successfully!")
                    print(f"\nNew Outline Preview:\n{new_outline[:500]}...\n")
                    
                    return {
                        'status': 'success',
                        'message': 'Outline regenerated, ready for re-review',
                        'outline': new_outline
                    }
                    
                except Exception as e:
                    error_msg = str(e)
                    self.db.create_log(book_id, 'outline', f'Error regenerating outline: {error_msg}', 'error')
                    self.notifier.notify_error(title, book_id, error_msg)
                    return {'status': 'error', 'message': error_msg}
        
        elif status_outline_notes == 'no' or not status_outline_notes:
            # Paused
            self.db.create_log(book_id, 'outline', 'Outline stage paused by user', 'warning')
            self.notifier.notify_paused(title, book_id, 'Outline status set to "no" or empty')
            return {
                'status': 'paused',
                'message': 'Outline stage paused. Set status_outline_notes to proceed.'
            }
        
        return {'status': 'unknown', 'message': 'Unknown outline status'}
    
    def can_proceed_to_chapters(self, book_id: str) -> bool:
        """Check if outline stage is complete and can proceed to chapters"""
        book = self.db.get_book(book_id)
        
        if not book:
            return False
        
        # Must have outline and status must be no_notes_needed
        has_outline = bool(book.get('outline'))
        status = book.get('status_outline_notes')
        
        return has_outline and status == 'no_notes_needed'
