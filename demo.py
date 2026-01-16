"""
Demo Script - Quick demonstration of the system
This script demonstrates the complete workflow with a simple example
"""
from main import BookGenerationOrchestrator
from database import DatabaseManager
import time

def demo_complete_workflow():
    """
    Demonstrates complete book generation workflow
    """
    print("\n" + "="*80)
    print("AUTOMATED BOOK GENERATION SYSTEM - DEMO")
    print("="*80 + "\n")
    
    # Initialize
    orchestrator = BookGenerationOrchestrator()
    db = DatabaseManager()
    
    # Demo Book 1: Simple AI Guide
    print("\n📚 Demo 1: Creating a book about Artificial Intelligence\n")
    
    book_id = orchestrator.create_book_project(
        title="Introduction to Artificial Intelligence",
        notes_on_outline_before="""
        Create a comprehensive outline for beginners covering:
        1. What is AI and its history
        2. Types of AI (Narrow vs General)
        3. Machine Learning basics
        4. Neural Networks introduction
        5. Real-world applications
        6. Ethical considerations
        7. Future of AI
        
        Target audience: Complete beginners with no technical background.
        Keep it accessible and engaging.
        """
    )
    
    print(f"✅ Book project created: {book_id}")
    print("\n⚙️  Configuring workflow for automatic execution...")
    
    # Set status fields for automatic workflow
    db.update_book(book_id, {
        'status_outline_notes': 'no_notes_needed',
        'chapter_notes_status': 'no_notes_needed',
        'final_review_notes_status': 'no_notes_needed'
    })
    
    print("✅ Workflow configured for automatic execution\n")
    print("-"*80)
    print("Starting workflow... This will take several minutes.")
    print("The system will:")
    print("  1. Generate outline")
    print("  2. Parse chapters from outline")
    print("  3. Generate each chapter with context from previous chapters")
    print("  4. Compile final book to DOCX and TXT")
    print("-"*80 + "\n")
    
    # Run workflow
    orchestrator.run_workflow(book_id)
    
    print("\n" + "="*80)
    print("DEMO COMPLETED!")
    print("="*80 + "\n")
    
    # Show status
    orchestrator.print_status(book_id)
    
    print("\n💡 Next Steps:")
    print("  1. Check the output/ folder for generated files")
    print("  2. View book data in Supabase database")
    print("  3. Check workflow_logs table for complete audit trail")
    print(f"  4. Run: python main.py status {book_id}")
    print("\n")

def demo_feedback_loop():
    """
    Demonstrates the feedback loop functionality
    """
    print("\n" + "="*80)
    print("FEEDBACK LOOP DEMONSTRATION")
    print("="*80 + "\n")
    
    orchestrator = BookGenerationOrchestrator()
    db = DatabaseManager()
    
    print("📚 Creating a book to demonstrate feedback loop...\n")
    
    book_id = orchestrator.create_book_project(
        title="Python Programming for Beginners",
        notes_on_outline_before="""
        Create a beginner-friendly outline covering:
        - Python basics
        - Data structures
        - Functions and modules
        - Object-oriented programming
        
        Keep it simple and practical.
        """
    )
    
    print(f"✅ Book created: {book_id}\n")
    
    # Generate outline but don't approve yet
    print("Step 1: Generating outline (will pause for review)...")
    result = orchestrator.outline_gen.process_outline_stage(book_id)
    print(f"Status: {result['status']}")
    print(f"Message: {result['message']}\n")
    
    if result['status'] == 'success':
        print("📄 Outline generated! Preview:")
        print("-"*80)
        print(result['outline'][:500] + "...\n")
        print("-"*80 + "\n")
        
        print("💭 Now imagine the editor reviews this and adds notes...")
        print("   For example: 'Add a chapter on debugging techniques'\n")
        
        # Simulate adding notes
        db.update_book(book_id, {
            'status_outline_notes': 'yes',
            'notes_on_outline_after': 'Add a chapter on debugging and error handling. Make the OOP section more detailed.'
        })
        
        print("Step 2: Regenerating outline with feedback...")
        result2 = orchestrator.outline_gen.process_outline_stage(book_id)
        print(f"Status: {result2['status']}")
        print(f"Message: {result2['message']}\n")
        
        if result2['status'] == 'success':
            print("📄 New outline with feedback incorporated:")
            print("-"*80)
            print(result2['outline'][:500] + "...\n")
            print("-"*80 + "\n")
    
    print("✅ Feedback loop demonstration complete!")
    print("\nThis shows how editors can:")
    print("  - Review generated content")
    print("  - Provide specific feedback")
    print("  - Get improved versions")
    print("  - Control workflow progression\n")

def demo_status_tracking():
    """
    Demonstrates status tracking and workflow control
    """
    print("\n" + "="*80)
    print("STATUS TRACKING DEMONSTRATION")
    print("="*80 + "\n")
    
    orchestrator = BookGenerationOrchestrator()
    db = DatabaseManager()
    
    # Create a book
    book_id = orchestrator.create_book_project(
        title="Demo Book for Status Tracking",
        notes_on_outline_before="Create a simple 3-chapter outline about web development"
    )
    
    print("📊 Initial Status:")
    orchestrator.print_status(book_id)
    
    # Generate outline
    db.update_book(book_id, {'status_outline_notes': 'no_notes_needed'})
    orchestrator.outline_gen.process_outline_stage(book_id)
    
    print("\n📊 After Outline Generation:")
    orchestrator.print_status(book_id)
    
    print("\n✅ Status tracking demonstration complete!")
    print("\nThe system tracks:")
    print("  - Current stage (outline, chapters, compilation)")
    print("  - Progress (chapters completed)")
    print("  - Gating status (waiting for approval)")
    print("  - Output files")
    print("\n")

def main():
    """Main demo entry point"""
    print("\nWelcome to the Automated Book Generation System Demo!")
    print("\nAvailable demos:")
    print("  1. Complete workflow (generates full book)")
    print("  2. Feedback loop demonstration")
    print("  3. Status tracking demonstration")
    print("\nChoose a demo (1-3) or press Enter for demo 1: ", end='')
    
    try:
        choice = input().strip()
        
        if choice == '2':
            demo_feedback_loop()
        elif choice == '3':
            demo_status_tracking()
        else:
            demo_complete_workflow()
            
    except KeyboardInterrupt:
        print("\n\n⏸️  Demo interrupted by user.")
    except Exception as e:
        print(f"\n❌ Error during demo: {str(e)}")
        print("\nPlease ensure:")
        print("  1. You have configured .env with valid credentials")
        print("  2. Database schema is set up in Supabase")
        print("  3. You have internet connection")

if __name__ == '__main__':
    main()
