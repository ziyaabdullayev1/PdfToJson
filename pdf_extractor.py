"""
PDF Data Extraction Tool using DocStrange
Extracts structured data from PDF files and converts to JSON format

This application uses DocStrange library:
Copyright (c) 2024 Nanonets
Licensed under MIT License - see LICENSE file for details
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

# Suppress common warnings for cleaner output
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="torch")
os.environ['TORCH_CUDA_ARCH_LIST'] = '7.5;8.0;8.6;8.9;9.0'

from docstrange import DocumentExtractor


class PDFExtractor:
    """Main class for PDF data extraction using DocStrange"""
    
    def __init__(self, use_gpu: bool = False, use_cpu: bool = True):
        """
        Initialize the PDF extractor
        
        Args:
            use_gpu (bool): Use GPU acceleration if available
            use_cpu (bool): Use CPU processing (default)
        """
        try:
            if use_gpu:
                self.extractor = DocumentExtractor(gpu=True)
                print("✓ GPU acceleration enabled")
            else:
                self.extractor = DocumentExtractor(cpu=use_cpu)
                print("✓ CPU processing enabled")
        except Exception as e:
            print(f"Error initializing DocumentExtractor: {e}")
            sys.exit(1)
    
    def extract_from_pdf(
        self, 
        pdf_path: str, 
        specified_fields: Optional[List[str]] = None,
        json_schema: Optional[Dict] = None,
        output_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Extract structured data from PDF file
        
        Args:
            pdf_path (str): Path to the PDF file
            specified_fields (List[str], optional): Specific fields to extract
            json_schema (Dict, optional): Custom JSON schema for output structure
            output_file (str, optional): Output JSON file path
            
        Returns:
            Dict: Extracted data in JSON format
        """
        
        # Validate PDF file exists
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        print(f"📄 Processing PDF: {pdf_path}")
        
        try:
            # Extract data from PDF
            result = self.extractor.extract(pdf_path)
            
            # Get structured data based on parameters
            if json_schema:
                print("🔧 Using custom JSON schema")
                extracted_data = result.extract_data(json_schema=json_schema)
            elif specified_fields:
                print(f"🎯 Extracting specific fields: {specified_fields}")
                extracted_data = result.extract_data(specified_fields=specified_fields)
            else:
                print("📊 Extracting all available data")
                extracted_data = result.extract_data()
            
            # Save to file if specified
            if output_file:
                self._save_json(extracted_data, output_file)
                print(f"💾 Data saved to: {output_file}")
            
            return extracted_data
            
        except Exception as e:
            print(f"❌ Error extracting data from PDF: {e}")
            raise
    
    def batch_extract(
        self, 
        pdf_directory: str, 
        output_directory: str = "output",
        specified_fields: Optional[List[str]] = None,
        json_schema: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Extract data from multiple PDF files in a directory
        
        Args:
            pdf_directory (str): Directory containing PDF files
            output_directory (str): Directory to save JSON outputs
            specified_fields (List[str], optional): Specific fields to extract
            json_schema (Dict, optional): Custom JSON schema for output structure
            
        Returns:
            Dict: Summary of batch processing results
        """
        
        if not os.path.exists(pdf_directory):
            raise FileNotFoundError(f"Directory not found: {pdf_directory}")
        
        # Create output directory
        os.makedirs(output_directory, exist_ok=True)
        
        pdf_files = list(Path(pdf_directory).glob("*.pdf"))
        
        if not pdf_files:
            print(f"⚠️ No PDF files found in {pdf_directory}")
            return {"processed": 0, "failed": 0, "results": []}
        
        print(f"🔄 Processing {len(pdf_files)} PDF files...")
        
        results = []
        processed = 0
        failed = 0
        
        for pdf_file in pdf_files:
            try:
                output_file = os.path.join(
                    output_directory, 
                    f"{pdf_file.stem}_extracted.json"
                )
                
                extracted_data = self.extract_from_pdf(
                    str(pdf_file),
                    specified_fields=specified_fields,
                    json_schema=json_schema,
                    output_file=output_file
                )
                
                results.append({
                    "file": str(pdf_file),
                    "status": "success",
                    "output": output_file,
                    "data_keys": list(extracted_data.keys()) if isinstance(extracted_data, dict) else []
                })
                processed += 1
                
            except Exception as e:
                print(f"❌ Failed to process {pdf_file}: {e}")
                results.append({
                    "file": str(pdf_file),
                    "status": "failed",
                    "error": str(e)
                })
                failed += 1
        
        summary = {
            "processed": processed,
            "failed": failed,
            "total": len(pdf_files),
            "results": results
        }
        
        # Save batch summary
        summary_file = os.path.join(output_directory, "batch_summary.json")
        self._save_json(summary, summary_file)
        
        print(f"✅ Batch processing complete: {processed} successful, {failed} failed")
        print(f"📋 Summary saved to: {summary_file}")
        
        return summary
    
    def _save_json(self, data: Any, file_path: str) -> None:
        """Save data to JSON file with proper formatting"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error saving JSON file {file_path}: {e}")
            raise


def get_sample_schemas() -> Dict[str, Dict]:
    """Return sample JSON schemas for common document types"""
    return {
        "invoice": {
            "invoice_number": "string",
            "vendor_name": "string",
            "vendor_address": "string",
            "invoice_date": "string",
            "due_date": "string",
            "total_amount": "number",
            "currency": "string",
            "line_items": [
                {
                    "description": "string",
                    "quantity": "number",
                    "unit_price": "number",
                    "total": "number"
                }
            ]
        },
        "contract": {
            "contract_number": "string",
            "parties": ["string"],
            "contract_date": "string",
            "start_date": "string",
            "end_date": "string",
            "total_value": "number",
            "currency": "string",
            "terms": ["string"],
            "signatures": ["string"]
        },
        "receipt": {
            "merchant_name": "string",
            "merchant_address": "string",
            "transaction_date": "string",
            "transaction_time": "string",
            "total_amount": "number",
            "tax_amount": "number",
            "currency": "string",
            "payment_method": "string",
            "items": [
                {
                    "name": "string",
                    "quantity": "number",
                    "price": "number"
                }
            ]
        }
    }


if __name__ == "__main__":
    # Example usage
    extractor = PDFExtractor()
    
    # Example: Extract all data from a single PDF
    # result = extractor.extract_from_pdf("sample.pdf", output_file="extracted_data.json")
    # print("Extracted data:", json.dumps(result, indent=2))
    
    print("PDF Extractor initialized successfully!")
    print("Use the CLI interface (cli.py) or web interface (app.py) for extraction.")
