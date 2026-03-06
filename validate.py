#!/usr/bin/env python3
"""
AI Humanizer - Setup Validation Script
Checks if all requirements are met before running the application
"""

import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ (Python {version.major}.{version.minor})")
        return True
    else:
        print(f"✗ (Python {version.major}.{version.minor} - Need 3.8+)")
        return False

def check_package(package_name):
    """Check if a package is installed"""
    try:
        __import__(package_name.replace('-', '_'))
        print(f"  ✓ {package_name}")
        return True
    except ImportError:
        print(f"  ✗ {package_name} (Not installed)")
        return False

def check_nltk_data():
    """Check if NLTK data is available"""
    print("Checking NLTK data...", end=" ")
    try:
        import nltk
        nltk.data.find('tokenizers/punkt')
        nltk.data.find('corpora/stopwords')
        print("✓")
        return True
    except:
        print("✗ (Run: python -m nltk.downloader punkt stopwords)")
        return False

def check_file_structure():
    """Check if all required files and directories exist"""
    print("\nChecking project structure...")
    
    required_files = [
        'run.py',
        'config.py',
        'requirements.txt',
        'app/__init__.py',
        'app/models.py',
        'app/nlp_processor.py',
        'app/text_humanizer.py',
        'templates/index.html',
        'static/css/style.css',
        'static/js/app.js',
        'chrome_extension/manifest.json',
        'chrome_extension/popup.html',
        'chrome_extension/popup.js',
        'README.md',
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = Path(__file__).parent / file_path
        if full_path.exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} (Not found)")
            all_exist = False
    
    return all_exist

def check_env_file():
    """Check if .env file exists"""
    print("\nChecking configuration files...")
    
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        print("  ✓ .env file exists")
        return True
    else:
        env_example = Path(__file__).parent / '.env.example'
        if env_example.exists():
            print("  ⚠ .env file missing (but .env.example exists)")
            print("    Run: copy .env.example .env (Windows) or cp .env.example .env (Unix)")
            return False
        else:
            print("  ⚠ Neither .env nor .env.example found")
            return False

def main():
    print("=" * 50)
    print("AI Humanizer - Setup Validation")
    print("=" * 50)
    print()
    
    checks_passed = 0
    checks_total = 0
    
    # Check Python version
    checks_total += 1
    if check_python_version():
        checks_passed += 1
    
    # Check installed packages
    print("\nChecking installed packages...")
    packages = [
        'flask',
        'flask_cors',
        'flask_sqlalchemy',
        'nltk',
        'textblob',
        'langdetect',
        'dotenv',
    ]
    
    installed = 0
    for pkg in packages:
        checks_total += 1
        if check_package(pkg):
            checks_passed += 1
            installed += 1
    
    if installed < len(packages):
        print(f"\n  Missing packages: {len(packages) - installed}")
        print("  Run: pip install -r requirements.txt")
    
    # Check NLTK data
    checks_total += 1
    if check_nltk_data():
        checks_passed += 1
    
    # Check file structure
    print()
    checks_total += 1
    if check_file_structure():
        checks_passed += 1
    
    # Check env file
    checks_total += 1
    check_env_file()  # Not critical, just informative
    
    # Summary
    print()
    print("=" * 50)
    print(f"Checks Passed: {checks_passed}/{checks_total}")
    print("=" * 50)
    
    if checks_passed >= checks_total - 1:  # Allow env file to be missing
        print("\n✓ All checks passed! Ready to run AI Humanizer")
        print("\nTo start the application:")
        print("  python run.py")
        print("\nThen open: http://localhost:5000")
        return 0
    else:
        print(f"\n✗ Some checks failed. Please fix the issues above.")
        print("\nFor help, see README.md or SETUP_GUIDE.md")
        return 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\nError during validation: {e}")
        sys.exit(1)
