"""
Notification System - Handles email and MS Teams notifications
"""
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from config import Config

class NotificationManager:
    """Manages notifications via Email and MS Teams"""
    
    def __init__(self):
        self.email_enabled = Config.is_email_enabled()
        self.teams_enabled = Config.is_teams_enabled()
    
    def send_email(self, subject: str, body: str) -> bool:
        """Send email notification"""
        if not self.email_enabled:
            print("Email notifications not configured. Skipping...")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = Config.SMTP_USERNAME
            msg['To'] = Config.NOTIFICATION_EMAIL
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT)
            server.starttls()
            server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
            
            text = msg.as_string()
            server.sendmail(Config.SMTP_USERNAME, Config.NOTIFICATION_EMAIL, text)
            server.quit()
            
            print(f"Email sent: {subject}")
            return True
            
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False
    
    def send_teams_message(self, title: str, message: str, color: str = "0078D4") -> bool:
        """Send MS Teams notification via webhook"""
        if not self.teams_enabled:
            print("MS Teams notifications not configured. Skipping...")
            return False
        
        try:
            payload = {
                "@type": "MessageCard",
                "@context": "http://schema.org/extensions",
                "themeColor": color,
                "title": title,
                "text": message
            }
            
            response = requests.post(Config.TEAMS_WEBHOOK_URL, json=payload)
            
            if response.status_code == 200:
                print(f"Teams message sent: {title}")
                return True
            else:
                print(f"Failed to send Teams message: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Failed to send Teams message: {str(e)}")
            return False
    
    def notify(self, subject: str, message: str, notification_type: str = 'info') -> None:
        """Send notification via all configured channels"""
        # Determine color based on notification type
        colors = {
            'info': '0078D4',      # Blue
            'success': '28A745',   # Green
            'warning': 'FFC107',   # Yellow
            'error': 'DC3545'      # Red
        }
        color = colors.get(notification_type, colors['info'])
        
        # Send via email
        self.send_email(subject, message)
        
        # Send via Teams
        self.send_teams_message(subject, message, color)
    
    # ==================== PREDEFINED NOTIFICATIONS ====================
    
    def notify_outline_ready(self, book_title: str, book_id: str) -> None:
        """Notify that outline is ready for review"""
        subject = f"📖 Outline Ready: {book_title}"
        message = f"""
The outline for "{book_title}" has been generated and is ready for review.

Book ID: {book_id}

Please review the outline in the database and update the status_outline_notes field:
- 'yes' if you want to add notes for revision
- 'no_notes_needed' to proceed to chapter generation
- 'no' or empty to pause
        """
        self.notify(subject, message, 'info')
    
    def notify_waiting_for_outline_notes(self, book_title: str, book_id: str) -> None:
        """Notify waiting for outline notes"""
        subject = f"⏳ Waiting for Notes: {book_title}"
        message = f"""
The system is waiting for outline notes for "{book_title}".

Book ID: {book_id}

Please add your notes in the notes_on_outline_after field and update status_outline_notes to 'no_notes_needed' to continue.
        """
        self.notify(subject, message, 'warning')
    
    def notify_waiting_for_chapter_notes(self, book_title: str, book_id: str, chapter_num: int) -> None:
        """Notify waiting for chapter notes"""
        subject = f"⏳ Waiting for Chapter Notes: {book_title}"
        message = f"""
The system is waiting for notes on Chapter {chapter_num} of "{book_title}".

Book ID: {book_id}
Chapter: {chapter_num}

Please add your notes in the chapter_notes field and update chapter_notes_status appropriately.
        """
        self.notify(subject, message, 'warning')
    
    def notify_chapter_complete(self, book_title: str, book_id: str, chapter_num: int, total_chapters: int) -> None:
        """Notify that a chapter is complete"""
        subject = f"✅ Chapter {chapter_num}/{total_chapters} Complete: {book_title}"
        message = f"""
Chapter {chapter_num} of "{book_title}" has been completed.

Book ID: {book_id}
Progress: {chapter_num}/{total_chapters} chapters

The system will continue with the next chapter.
        """
        self.notify(subject, message, 'success')
    
    def notify_all_chapters_complete(self, book_title: str, book_id: str) -> None:
        """Notify that all chapters are complete"""
        subject = f"🎉 All Chapters Complete: {book_title}"
        message = f"""
All chapters for "{book_title}" have been completed!

Book ID: {book_id}

Please review and set final_review_notes_status to proceed with compilation.
        """
        self.notify(subject, message, 'success')
    
    def notify_book_compiled(self, book_title: str, book_id: str, output_path: str) -> None:
        """Notify that book compilation is complete"""
        subject = f"🎊 Book Complete: {book_title}"
        message = f"""
The book "{book_title}" has been successfully compiled!

Book ID: {book_id}
Output Path: {output_path}

The final draft is ready for download.
        """
        self.notify(subject, message, 'success')
    
    def notify_error(self, book_title: str, book_id: str, error_message: str) -> None:
        """Notify about an error"""
        subject = f"❌ Error: {book_title}"
        message = f"""
An error occurred while processing "{book_title}".

Book ID: {book_id}
Error: {error_message}

Please check the system logs for more details.
        """
        self.notify(subject, message, 'error')
    
    def notify_paused(self, book_title: str, book_id: str, reason: str) -> None:
        """Notify that workflow is paused"""
        subject = f"⏸️ Workflow Paused: {book_title}"
        message = f"""
The workflow for "{book_title}" has been paused.

Book ID: {book_id}
Reason: {reason}

Please provide the required input to continue.
        """
        self.notify(subject, message, 'warning')
