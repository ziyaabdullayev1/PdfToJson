#!/usr/bin/env python3
"""
Example usage of the PDF Data Extraction Tool
Demonstrates various ways to use the PDFExtractor class
"""

import json
from pdf_extractor import PDFExtractor, get_sample_schemas


def example_basic_extraction():
    """Example 1: Basic extraction from a PDF file"""
    print("=" * 60)
    print("Example 1: Basic PDF Data Extraction")
    print("=" * 60)
    
    # Initialize the extractor
    extractor = PDFExtractor()
    
    # Example PDF path (replace with your actual PDF)
    pdf_path = "sample_invoice.pdf"
    
    try:
        # Extract all available data
        result = extractor.extract_from_pdf(
            pdf_path,
            output_file="basic_extraction.json"
        )
        
        print("✅ Basic extraction completed!")
        print("📄 Extracted data keys:", list(result.keys()) if isinstance(result, dict) else "Non-dict result")
        print("💾 Saved to: basic_extraction.json")
        
    except FileNotFoundError:
        print(f"⚠️ PDF file not found: {pdf_path}")
        print("   Please place a PDF file named 'sample_invoice.pdf' in the current directory")
    except Exception as e:
        print(f"❌ Error: {e}")


def example_specific_fields():
    """Example 2: Extract specific fields from PDF"""
    print("\n" + "=" * 60)
    print("Example 2: Extract Specific Fields")
    print("=" * 60)
    
    extractor = PDFExtractor()
    pdf_path = "sample_invoice.pdf"
    
    # Define specific fields to extract
    fields_to_extract = [
        "invoice_number",
        "vendor_name", 
        "total_amount",
        "invoice_date",
        "due_date"
    ]
    
    try:
        result = extractor.extract_from_pdf(
            pdf_path,
            specified_fields=fields_to_extract,
            output_file="specific_fields.json"
        )
        
        print("✅ Field-specific extraction completed!")
        print("🎯 Requested fields:", fields_to_extract)
        print("📊 Extracted data:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except FileNotFoundError:
        print(f"⚠️ PDF file not found: {pdf_path}")
    except Exception as e:
        print(f"❌ Error: {e}")


def example_schema_extraction():
    """Example 3: Use predefined schema for extraction"""
    print("\n" + "=" * 60)
    print("Example 3: Schema-based Extraction")
    print("=" * 60)
    
    extractor = PDFExtractor()
    pdf_path = "sample_invoice.pdf"
    
    # Get the invoice schema
    schemas = get_sample_schemas()
    invoice_schema = schemas['invoice']
    
    print("📋 Using invoice schema:")
    print(json.dumps(invoice_schema, indent=2))
    
    try:
        result = extractor.extract_from_pdf(
            pdf_path,
            json_schema=invoice_schema,
            output_file="schema_extraction.json"
        )
        
        print("\n✅ Schema-based extraction completed!")
        print("📊 Structured result:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except FileNotFoundError:
        print(f"⚠️ PDF file not found: {pdf_path}")
    except Exception as e:
        print(f"❌ Error: {e}")


def example_batch_processing():
    """Example 4: Batch processing multiple PDFs"""
    print("\n" + "=" * 60)
    print("Example 4: Batch Processing")
    print("=" * 60)
    
    extractor = PDFExtractor()
    
    # Directory containing PDF files (create this directory and add PDFs)
    pdf_directory = "sample_pdfs"
    output_directory = "batch_output"
    
    try:
        summary = extractor.batch_extract(
            pdf_directory,
            output_directory=output_directory,
            specified_fields=["invoice_number", "total_amount", "vendor_name"]
        )
        
        print("✅ Batch processing completed!")
        print("📋 Processing summary:")
        print(f"   Total files: {summary['total']}")
        print(f"   Processed: {summary['processed']}")
        print(f"   Failed: {summary['failed']}")
        print(f"   Output directory: {output_directory}")
        
    except FileNotFoundError:
        print(f"⚠️ Directory not found: {pdf_directory}")
        print("   Create a 'sample_pdfs' directory and add PDF files to test batch processing")
    except Exception as e:
        print(f"❌ Error: {e}")


def example_custom_schema():
    """Example 5: Using a custom JSON schema"""
    print("\n" + "=" * 60)
    print("Example 5: Custom Schema Extraction")
    print("=" * 60)
    
    extractor = PDFExtractor()
    pdf_path = "sample_contract.pdf"
    
    # Define a custom schema for contract documents
    custom_contract_schema = {
        "document_type": "string",
        "contract_id": "string",
        "party_a": {
            "name": "string",
            "address": "string",
            "contact": "string"
        },
        "party_b": {
            "name": "string", 
            "address": "string",
            "contact": "string"
        },
        "contract_value": "number",
        "currency": "string",
        "start_date": "string",
        "end_date": "string",
        "key_terms": ["string"],
        "payment_schedule": [
            {
                "due_date": "string",
                "amount": "number",
                "description": "string"
            }
        ]
    }
    
    print("📋 Custom contract schema:")
    print(json.dumps(custom_contract_schema, indent=2))
    
    try:
        result = extractor.extract_from_pdf(
            pdf_path,
            json_schema=custom_contract_schema,
            output_file="custom_schema_extraction.json"
        )
        
        print("\n✅ Custom schema extraction completed!")
        print("📊 Extracted contract data:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except FileNotFoundError:
        print(f"⚠️ PDF file not found: {pdf_path}")
        print("   This example expects a contract PDF file")
    except Exception as e:
        print(f"❌ Error: {e}")


def show_available_schemas():
    """Display all available predefined schemas"""
    print("\n" + "=" * 60)
    print("Available Predefined Schemas")
    print("=" * 60)
    
    schemas = get_sample_schemas()
    
    for schema_name, schema_definition in schemas.items():
        print(f"\n📋 {schema_name.upper()} Schema:")
        print(json.dumps(schema_definition, indent=2))


def main():
    """Run all examples"""
    print("🚀 PDF Data Extraction - Example Usage")
    print("🔧 Powered by DocStrange AI")
    print()
    
    # Show available schemas first
    show_available_schemas()
    
    # Run examples
    example_basic_extraction()
    example_specific_fields() 
    example_schema_extraction()
    example_batch_processing()
    example_custom_schema()
    
    print("\n" + "=" * 60)
    print("📚 Additional Usage Options")
    print("=" * 60)
    print()
    print("🖥️ Command Line Interface:")
    print("   python cli.py extract your_document.pdf")
    print("   python cli.py batch ./pdf_folder")
    print("   python cli.py schemas --type invoice")
    print()
    print("🌐 Web Interface:")
    print("   python app.py")
    print("   Then open: http://localhost:5000")
    print()
    print("📖 For more help:")
    print("   python cli.py --help")
    print("   python cli.py setup")


if __name__ == "__main__":
    main()
