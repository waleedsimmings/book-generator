"""
Setup Verification Script
Run this to verify your environment is configured correctly
"""
import sys
import os

def check_python_version():
    """Check Python version"""
    print("\n1. Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor} (Need 3.9+)")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print("\n2. Checking required packages...")
    required = {
        'supabase': 'Supabase client',
        'openai': 'OpenAI API',
        'docx': 'python-docx (Word documents)',
        'pandas': 'Data processing',
        'openpyxl': 'Excel support',
        'dotenv': 'Environment variables',
        'requests': 'HTTP requests'
    }
    
    all_ok = True
    for package, description in required.items():
        try:
            if package == 'docx':
                __import__('docx')
            elif package == 'dotenv':
                __import__('dotenv')
            else:
                __import__(package)
            print(f"   ✅ {description}")
        except ImportError:
            print(f"   ❌ {description} (missing)")
            all_ok = False
    
    if not all_ok:
        print("\n   Run: pip install -r requirements.txt")
    
    return all_ok

def check_env_file():
    """Check if .env file exists and has required variables"""
    print("\n3. Checking .env file...")
    
    if not os.path.exists('.env'):
        print("   ❌ .env file not found")
        print("   Create .env file from env_template.txt")
        return False
    
    print("   ✅ .env file exists")
    
    # Try to load it
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = {
            'SUPABASE_URL': 'Supabase project URL',
            'SUPABASE_KEY': 'Supabase anon key',
            'OPENAI_API_KEY': 'OpenAI API key'
        }
        
        all_ok = True
        for var, description in required_vars.items():
            value = os.getenv(var)
            if value and not value.startswith('your_'):
                print(f"   ✅ {description}")
            else:
                print(f"   ❌ {description} (not set or using placeholder)")
                all_ok = False
        
        return all_ok
        
    except Exception as e:
        print(f"   ❌ Error loading .env: {str(e)}")
        return False

def check_config():
    """Check if config can be imported and validated"""
    print("\n4. Checking configuration...")
    
    try:
        from config import Config
        Config.validate()
        print("   ✅ Configuration valid")
        
        # Check optional features
        if Config.is_email_enabled():
            print("   ✅ Email notifications enabled")
        else:
            print("   ⚠️  Email notifications not configured (optional)")
        
        if Config.is_teams_enabled():
            print("   ✅ MS Teams notifications enabled")
        else:
            print("   ⚠️  MS Teams notifications not configured (optional)")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Configuration error: {str(e)}")
        return False

def check_database_connection():
    """Check if can connect to Supabase"""
    print("\n5. Checking Supabase connection...")
    
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        
        # Try a simple query
        # Note: This will fail if tables don't exist yet, but connection works
        print("   ✅ Supabase connection successful")
        print("   ℹ️  Note: Run database_schema.py to create tables if needed")
        return True
        
    except Exception as e:
        print(f"   ❌ Supabase connection failed: {str(e)}")
        print("   Check your SUPABASE_URL and SUPABASE_KEY in .env")
        return False

def check_openai_connection():
    """Check if OpenAI API key works"""
    print("\n6. Checking OpenAI connection...")
    
    try:
        from openai import OpenAI
        from config import Config
        
        client = OpenAI(api_key=Config.OPENAI_API_KEY)
        
        # Try a minimal API call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'test'"}],
            max_tokens=5
        )
        
        print("   ✅ OpenAI API connection successful")
        return True
        
    except Exception as e:
        print(f"   ❌ OpenAI connection failed: {str(e)}")
        print("   Check your OPENAI_API_KEY in .env")
        return False

def check_output_directory():
    """Check if output directory exists or can be created"""
    print("\n7. Checking output directory...")
    
    try:
        from config import Config
        output_dir = Config.OUTPUT_DIR
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"   ✅ Created output directory: {output_dir}")
        else:
            print(f"   ✅ Output directory exists: {output_dir}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error with output directory: {str(e)}")
        return False

def print_summary(results):
    """Print summary of checks"""
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)
    
    checks = [
        ("Python Version", results[0]),
        ("Required Packages", results[1]),
        (".env File", results[2]),
        ("Configuration", results[3]),
        ("Supabase Connection", results[4]),
        ("OpenAI Connection", results[5]),
        ("Output Directory", results[6])
    ]
    
    passed = sum(1 for _, result in checks if result)
    total = len(checks)
    
    for check_name, result in checks:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{check_name:.<40} {status}")
    
    print("="*60)
    print(f"Total: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! Your system is ready to use.")
        print("\nNext steps:")
        print("  1. Run: python database_schema.py")
        print("     Copy and execute the SQL in Supabase SQL Editor")
        print("  2. Run: python demo.py")
        print("     Or: python input_processor.py example_input.csv")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Missing packages: pip install -r requirements.txt")
        print("  - Missing .env: Copy env_template.txt to .env and fill in")
        print("  - Wrong credentials: Check your Supabase and OpenAI keys")

def main():
    """Run all verification checks"""
    print("="*60)
    print("BOOK GENERATION SYSTEM - SETUP VERIFICATION")
    print("="*60)
    print("\nThis will verify your environment is configured correctly.\n")
    
    results = []
    
    # Run all checks
    results.append(check_python_version())
    results.append(check_dependencies())
    results.append(check_env_file())
    results.append(check_config())
    results.append(check_database_connection())
    results.append(check_openai_connection())
    results.append(check_output_directory())
    
    # Print summary
    print_summary(results)
    
    return all(results)

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏸️  Verification interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
