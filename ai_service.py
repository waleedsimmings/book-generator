"""
AI Service - Handles all OpenAI GPT interactions
"""
from openai import OpenAI
from typing import List, Dict
from config import Config

class AIService:
    """Manages AI operations using OpenAI GPT"""
    
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL
    
    def generate_outline(self, title: str, notes_before: str = None, notes_after: str = None) -> str:
        """
        Generate book outline based on title and notes
        
        Args:
            title: Book title
            notes_before: Notes provided before outline generation
            notes_after: Notes provided after reviewing initial outline
            
        Returns:
            Generated outline as string
        """
        system_prompt = """You are an expert book outline creator. Create detailed, well-structured book outlines 
that include chapter titles and brief descriptions. Format the outline clearly with numbered chapters."""
        
        user_prompt = f"Create a detailed outline for a book titled: '{title}'\n\n"
        
        if notes_after:
            # Regeneration with feedback
            user_prompt += f"Previous outline needs revision based on this feedback:\n{notes_after}\n\n"
            user_prompt += "Please create an improved outline incorporating this feedback."
        elif notes_before:
            # Initial generation with guidance
            user_prompt += f"Additional guidance:\n{notes_before}\n\n"
            user_prompt += "Create the outline following this guidance."
        else:
            user_prompt += "Create a comprehensive outline with 8-12 chapters."
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            outline = response.choices[0].message.content
            return outline
            
        except Exception as e:
            raise Exception(f"Failed to generate outline: {str(e)}")
    
    def parse_outline_chapters(self, outline: str) -> List[Dict[str, str]]:
        """
        Parse outline to extract chapter titles
        
        Returns:
            List of dicts with chapter_number and chapter_title
        """
        chapters = []
        lines = outline.split('\n')
        chapter_num = 1
        
        for line in lines:
            line = line.strip()
            # Look for numbered chapters or "Chapter X:" format
            if line and any(marker in line.lower() for marker in ['chapter', 'ch.', f'{chapter_num}.']):
                # Clean up the line to extract title
                title = line
                # Remove common prefixes
                for prefix in [f'Chapter {chapter_num}:', f'Chapter {chapter_num} -', 
                              f'Chapter {chapter_num}.', f'{chapter_num}.', f'Ch. {chapter_num}:']:
                    if prefix.lower() in title.lower():
                        title = title[title.lower().find(prefix.lower()) + len(prefix):].strip()
                        break
                
                if title:
                    chapters.append({
                        'chapter_number': chapter_num,
                        'chapter_title': title[:200]  # Limit title length
                    })
                    chapter_num += 1
        
        return chapters
    
    def generate_chapter(self, title: str, outline: str, chapter_number: int, 
                        chapter_title: str, previous_summaries: List[Dict] = None,
                        chapter_notes: str = None) -> str:
        """
        Generate a chapter with context from previous chapters
        
        Args:
            title: Book title
            outline: Full book outline
            chapter_number: Current chapter number
            chapter_title: Current chapter title
            previous_summaries: Summaries of previous chapters for context
            chapter_notes: Optional notes for regeneration
            
        Returns:
            Generated chapter content
        """
        system_prompt = """You are an expert book writer. Write engaging, well-researched chapters that flow naturally 
and maintain consistency with the overall book narrative. Use clear, accessible language and structure content logically."""
        
        user_prompt = f"Book Title: {title}\n\n"
        user_prompt += f"Full Outline:\n{outline}\n\n"
        
        # Add context from previous chapters
        if previous_summaries and len(previous_summaries) > 0:
            user_prompt += "Context from previous chapters:\n"
            for summary in previous_summaries:
                user_prompt += f"- Chapter {summary['chapter_number']}: {summary['chapter_title']}\n"
                if summary.get('chapter_summary'):
                    user_prompt += f"  Summary: {summary['chapter_summary']}\n"
            user_prompt += "\n"
        
        user_prompt += f"Write Chapter {chapter_number}: {chapter_title}\n\n"
        
        if chapter_notes:
            user_prompt += f"Incorporate this feedback:\n{chapter_notes}\n\n"
        
        user_prompt += "Write a comprehensive chapter (2000-3000 words) that:\n"
        user_prompt += "1. Follows naturally from previous chapters\n"
        user_prompt += "2. Covers the topic thoroughly\n"
        user_prompt += "3. Maintains the book's overall narrative\n"
        user_prompt += "4. Is engaging and well-structured"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            chapter_content = response.choices[0].message.content
            return chapter_content
            
        except Exception as e:
            raise Exception(f"Failed to generate chapter: {str(e)}")
    
    def generate_chapter_summary(self, chapter_content: str, chapter_title: str) -> str:
        """
        Generate a summary of a chapter for context in future chapters
        
        Args:
            chapter_content: Full chapter text
            chapter_title: Chapter title
            
        Returns:
            Brief summary (200-300 words)
        """
        system_prompt = """You are an expert at summarizing content. Create concise summaries that capture 
the key points, themes, and important details."""
        
        user_prompt = f"Summarize this chapter in 200-300 words:\n\nChapter: {chapter_title}\n\n{chapter_content}"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.5,
                max_tokens=500
            )
            
            summary = response.choices[0].message.content
            return summary
            
        except Exception as e:
            raise Exception(f"Failed to generate summary: {str(e)}")
    
    def enhance_with_research(self, topic: str, max_results: int = 5) -> str:
        """
        Optional: Use GPT to suggest research topics or generate research-backed content
        Note: This uses the model's training data. For real-time web search, 
        integrate SerpAPI, Brave Search, or use OpenAI's web search models.
        
        Args:
            topic: Topic to research
            max_results: Number of key points to include
            
        Returns:
            Research summary
        """
        system_prompt = """You are a research assistant. Provide factual, well-sourced information 
on topics based on your knowledge. Include key facts, statistics, and important context."""
        
        user_prompt = f"Provide {max_results} key research points about: {topic}\n\n"
        user_prompt += "Include important facts, context, and relevant information that would be useful for writing a book chapter."
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.5,
                max_tokens=1000
            )
            
            research = response.choices[0].message.content
            return research
            
        except Exception as e:
            raise Exception(f"Failed to generate research: {str(e)}")
