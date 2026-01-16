"""
Configuration Manager - Handles environment variables and settings
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the book generation system"""
    
    # Supabase Configuration
    SUPABASE_URL = os.getenv('SUPABASE_URL')
    SUPABASE_KEY = os.getenv('SUPABASE_KEY')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
    
    # Email Configuration
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    NOTIFICATION_EMAIL = os.getenv('NOTIFICATION_EMAIL')
    
    # MS Teams Configuration
    TEAMS_WEBHOOK_URL = os.getenv('TEAMS_WEBHOOK_URL')
    
    # Output Configuration
    OUTPUT_DIR = os.getenv('OUTPUT_DIR', 'output')
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        missing = []
        
        if not cls.SUPABASE_URL:
            missing.append('SUPABASE_URL')
        if not cls.SUPABASE_KEY:
            missing.append('SUPABASE_KEY')
        if not cls.OPENAI_API_KEY:
            missing.append('OPENAI_API_KEY')
            
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        
        return True
    
    @classmethod
    def is_email_enabled(cls):
        """Check if email notifications are configured"""
        return all([cls.SMTP_USERNAME, cls.SMTP_PASSWORD, cls.NOTIFICATION_EMAIL])
    
    @classmethod
    def is_teams_enabled(cls):
        """Check if MS Teams notifications are configured"""
        return bool(cls.TEAMS_WEBHOOK_URL)
