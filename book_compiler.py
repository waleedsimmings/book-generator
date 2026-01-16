"""
Book Compiler - Compiles final book from chapters and exports to various formats
"""
import os
from datetime import datetime
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from database import DatabaseManager
from notifications import NotificationManager
from typing import Dict
from config import Config

class BookCompiler:
    """Compiles chapters into final book and exports to file formats"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.notifier = NotificationManager()
        self.output_dir = Config.OUTPUT_DIR
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
    
    def can_compile(self, book_id: str) -> Dict[str, any]:
        """
        Check if book is ready for compilation based on business logic
        
        Returns:
            Dict with can_compile boolean and reason
        """
        book = self.db.get_book(book_id)
        
        if not book:
            return {'can_compile': False, 'reason': 'Book not found'}
        
        # Check if all chapters exist
        chapters = self.db.get_all_chapters(book_id)
        if not chapters:
            return {'can_compile': False, 'reason': 'No chapters found'}
        
        # Check if all chapters have content
        incomplete = [ch['chapter_number'] for ch in chapters if not ch.get('chapter_content')]
        if incomplete:
            return {'can_compile': False, 'reason': f'Chapters {incomplete} incomplete'}
        
        # Check final_review_notes_status
        final_status = book.get('final_review_notes_status')
        
        if final_status == 'no' or not final_status:
            return {'can_compile': False, 'reason': 'Final review status is "no" or empty - paused'}
        
        if final_status == 'yes':
            # Need to wait for final review notes (future enhancement)
            # For now, we'll allow compilation
            pass
        
        if final_status == 'no_notes_needed':
            # Good to go
            pass
        
        return {'can_compile': True, 'reason': 'Ready for compilation'}
    
    def compile_book(self, book_id: str) -> Dict[str, any]:
        """
        Compile all chapters into final book formats
        
        Returns:
            Dict with status, message, and file paths
        """
        # Check if compilation is allowed
        check = self.can_compile(book_id)
        if not check['can_compile']:
            return {'status': 'paused', 'message': check['reason']}
        
        book = self.db.get_book(book_id)
        title = book['title']
        
        try:
            print(f"\n📚 Compiling book: {title}")
            self.db.create_log(book_id, 'compilation', 'Starting book compilation...', 'info')
            
            # Get all chapters in order
            chapters = self.db.get_all_chapters(book_id)
            
            # Generate file paths
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '_')).strip()
            safe_title = safe_title.replace(' ', '_')
            
            docx_path = os.path.join(self.output_dir, f"{safe_title}_{timestamp}.docx")
            txt_path = os.path.join(self.output_dir, f"{safe_title}_{timestamp}.txt")
            
            # Export to DOCX
            print("Creating DOCX file...")
            self._export_to_docx(book, chapters, docx_path)
            
            # Export to TXT
            print("Creating TXT file...")
            self._export_to_txt(book, chapters, txt_path)
            
            # Update database
            self.db.update_book_output_status(book_id, 'completed', docx_path)
            self.db.create_log(book_id, 'compilation', f'Book compiled successfully: {docx_path}', 'info')
            
            # Send notification
            self.notifier.notify_book_compiled(title, book_id, docx_path)
            
            print(f"\n✅ Book compiled successfully!")
            print(f"   DOCX: {docx_path}")
            print(f"   TXT: {txt_path}")
            
            return {
                'status': 'success',
                'message': 'Book compiled successfully',
                'docx_path': docx_path,
                'txt_path': txt_path
            }
            
        except Exception as e:
            error_msg = str(e)
            self.db.create_log(book_id, 'compilation', f'Error compiling book: {error_msg}', 'error')
            self.notifier.notify_error(title, book_id, error_msg)
            return {'status': 'error', 'message': error_msg}
    
    def _export_to_docx(self, book: Dict, chapters: list, output_path: str) -> None:
        """Export book to DOCX format"""
        doc = Document()
        
        # Add title page
        title = book['title']
        title_para = doc.add_paragraph()
        title_run = title_para.add_run(title)
        title_run.font.size = Pt(28)
        title_run.bold = True
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add some space
        doc.add_paragraph()
        doc.add_paragraph()
        
        # Add generation date
        date_para = doc.add_paragraph()
        date_run = date_para.add_run(f"Generated on {datetime.now().strftime('%B %d, %Y')}")
        date_run.font.size = Pt(12)
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add page break
        doc.add_page_break()
        
        # Add table of contents (chapter list)
        toc_heading = doc.add_heading('Table of Contents', level=1)
        for chapter in chapters:
            doc.add_paragraph(
                f"Chapter {chapter['chapter_number']}: {chapter['chapter_title']}",
                style='List Number'
            )
        
        doc.add_page_break()
        
        # Add each chapter
        for chapter in chapters:
            # Chapter heading
            chapter_title = f"Chapter {chapter['chapter_number']}: {chapter['chapter_title']}"
            doc.add_heading(chapter_title, level=1)
            
            # Chapter content
            content = chapter.get('chapter_content', '')
            
            # Split into paragraphs and add
            paragraphs = content.split('\n\n')
            for para_text in paragraphs:
                if para_text.strip():
                    para = doc.add_paragraph(para_text.strip())
                    para.paragraph_format.line_spacing = 1.5
            
            # Add page break after each chapter (except last)
            if chapter != chapters[-1]:
                doc.add_page_break()
        
        # Save document
        doc.save(output_path)
    
    def _export_to_txt(self, book: Dict, chapters: list, output_path: str) -> None:
        """Export book to plain text format"""
        with open(output_path, 'w', encoding='utf-8') as f:
            # Write title
            title = book['title']
            f.write("=" * 80 + "\n")
            f.write(title.center(80) + "\n")
            f.write("=" * 80 + "\n\n")
            
            # Write generation date
            f.write(f"Generated on {datetime.now().strftime('%B %d, %Y')}".center(80) + "\n\n")
            
            # Write table of contents
            f.write("\n" + "TABLE OF CONTENTS".center(80) + "\n")
            f.write("-" * 80 + "\n")
            for chapter in chapters:
                f.write(f"Chapter {chapter['chapter_number']}: {chapter['chapter_title']}\n")
            
            f.write("\n" + "=" * 80 + "\n\n\n")
            
            # Write each chapter
            for chapter in chapters:
                # Chapter heading
                chapter_title = f"CHAPTER {chapter['chapter_number']}: {chapter['chapter_title'].upper()}"
                f.write("\n" + chapter_title + "\n")
                f.write("-" * len(chapter_title) + "\n\n")
                
                # Chapter content
                content = chapter.get('chapter_content', '')
                f.write(content)
                
                f.write("\n\n" + "=" * 80 + "\n\n")
