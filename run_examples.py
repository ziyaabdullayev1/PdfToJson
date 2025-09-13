#!/usr/bin/env python3
"""
Quick start script to run the PDF extraction examples
Creates sample directories and demonstrates all features
"""

import os
import sys
from pathlib import Path


def create_sample_directories():
    """Create necessary directories for examples"""
    directories = [
        'sample_pdfs',
        'uploads', 
        'output',
        'batch_output',
        'templates'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def create_sample_files():
    """Create sample configuration files"""
    
    # Create a sample custom schema file
    custom_schema = {
        "document_type": "string",
        "company_name": "string", 
        "document_date": "string",
        "total_value": "number",
        "key_points": ["string"]
    }
    
    import json
    with open('custom_schema.json', 'w') as f:
        json.dump(custom_schema, f, indent=2)
    
    print("✓ Created sample custom schema: custom_schema.json")


def show_usage_instructions():
    """Display usage instructions"""
    print("\n" + "="*60)
    print("🚀 PDF Data Extractor - Quick Start Guide")
    print("="*60)
    print()
    print("1. INSTALL DEPENDENCIES:")
    print("   pip install -r requirements.txt")
    print()
    print("2. ADD YOUR PDF FILES:")
    print("   • Place PDF files in the current directory")
    print("   • Or add multiple PDFs to 'sample_pdfs/' folder for batch processing")
    print()
    print("3. COMMAND LINE USAGE:")
    print("   # Extract from single PDF")
    print("   python cli.py extract your_document.pdf")
    print()
    print("   # Extract specific fields")
    print("   python cli.py extract invoice.pdf --fields 'invoice_number,total_amount'")
    print()
    print("   # Use predefined schema")
    print("   python cli.py extract invoice.pdf --schema invoice")
    print()
    print("   # Batch processing")
    print("   python cli.py batch sample_pdfs/ --output-dir results/")
    print()
    print("   # View available schemas")
    print("   python cli.py schemas")
    print()
    print("4. WEB INTERFACE:")
    print("   python app.py")
    print("   Then open: http://localhost:5000")
    print()
    print("5. PYTHON API:")
    print("   python example_usage.py")
    print()
    print("6. GET HELP:")
    print("   python cli.py --help")
    print("   python cli.py setup")
    print()
    print("="*60)
    print("📁 Project Structure:")
    print("="*60)
    
    files = [
        ("pdf_extractor.py", "Main extraction module"),
        ("cli.py", "Command-line interface"), 
        ("app.py", "Web interface"),
        ("example_usage.py", "Usage examples"),
        ("requirements.txt", "Dependencies"),
        ("README.md", "Full documentation")
    ]
    
    for filename, description in files:
        status = "✓" if os.path.exists(filename) else "✗"
        print(f"   {status} {filename:<20} - {description}")
    
    print()
    print("📋 Sample Directories:")
    directories = [
        ("sample_pdfs/", "Place PDFs here for batch processing"),
        ("uploads/", "Web interface uploads (auto-created)"),
        ("output/", "Extraction results (auto-created)"),
        ("templates/", "Web interface templates (auto-created)")
    ]
    
    for dirname, description in directories:
        status = "✓" if os.path.exists(dirname) else "✗"  
        print(f"   {status} {dirname:<15} - {description}")


def check_dependencies():
    """Check if required dependencies are installed"""
    print("\n🔍 Checking Dependencies...")
    
    required_packages = [
        'docstrange',
        'click', 
        'flask',
        'werkzeug'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✓ {package}")
        except ImportError:
            print(f"   ✗ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("   Install with: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies are installed!")
        return True


def main():
    """Main setup and demonstration function"""
    print("🛠️ Setting up PDF Data Extractor...")
    print()
    
    # Create directories
    create_sample_directories()
    
    # Create sample files
    create_sample_files()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    # Show usage instructions
    show_usage_instructions()
    
    if not deps_ok:
        print("\n⚠️ Please install dependencies first:")
        print("   pip install -r requirements.txt")
        print("\nThen run this script again or start using the tools directly.")
    else:
        print("\n🎉 Setup complete! You can now:")
        print("   • Add PDF files and run: python cli.py extract your_file.pdf")
        print("   • Start web interface: python app.py")
        print("   • Run examples: python example_usage.py")
    
    print(f"\n📍 Current directory: {os.getcwd()}")


if __name__ == "__main__":
    main()
