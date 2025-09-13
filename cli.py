#!/usr/bin/env python3
"""
Command Line Interface for PDF Data Extraction
Usage: python cli.py [OPTIONS] PDF_PATH
"""

import click
import json
import os
import sys
from pathlib import Path
from pdf_extractor import PDFExtractor, get_sample_schemas


@click.group()
def cli():
    """PDF Data Extraction Tool using DocStrange"""
    pass


@cli.command()
@click.argument('pdf_path', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output JSON file path')
@click.option('--fields', '-f', help='Comma-separated list of specific fields to extract')
@click.option('--schema', '-s', type=click.Choice(['invoice', 'contract', 'receipt', 'custom']), 
              help='Use predefined schema for document type')
@click.option('--schema-file', help='Path to custom JSON schema file')
@click.option('--gpu', is_flag=True, help='Use GPU acceleration if available')
@click.option('--pretty', is_flag=True, help='Pretty print JSON output to console')
def extract(pdf_path, output, fields, schema, schema_file, gpu, pretty):
    """Extract structured data from a single PDF file"""
    
    try:
        # Initialize extractor
        extractor = PDFExtractor(use_gpu=gpu, use_cpu=not gpu)
        
        # Parse specified fields
        specified_fields = None
        if fields:
            specified_fields = [field.strip() for field in fields.split(',')]
            click.echo(f"🎯 Extracting fields: {specified_fields}")
        
        # Handle JSON schema
        json_schema = None
        if schema_file:
            try:
                with open(schema_file, 'r', encoding='utf-8') as f:
                    json_schema = json.load(f)
                click.echo(f"🔧 Using custom schema from: {schema_file}")
            except Exception as e:
                click.echo(f"❌ Error loading schema file: {e}", err=True)
                sys.exit(1)
        elif schema:
            schemas = get_sample_schemas()
            if schema in schemas:
                json_schema = schemas[schema]
                click.echo(f"🔧 Using predefined {schema} schema")
        
        # Set default output file if not specified
        if not output:
            pdf_name = Path(pdf_path).stem
            output = f"{pdf_name}_extracted.json"
        
        # Extract data
        click.echo(f"📄 Processing: {pdf_path}")
        result = extractor.extract_from_pdf(
            pdf_path,
            specified_fields=specified_fields,
            json_schema=json_schema,
            output_file=output
        )
        
        # Display results
        click.echo(f"✅ Extraction completed successfully!")
        click.echo(f"💾 Output saved to: {output}")
        
        if pretty:
            click.echo("\n📊 Extracted Data:")
            click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('pdf_directory', type=click.Path(exists=True))
@click.option('--output-dir', '-o', default='output', help='Output directory for JSON files')
@click.option('--fields', '-f', help='Comma-separated list of specific fields to extract')
@click.option('--schema', '-s', type=click.Choice(['invoice', 'contract', 'receipt']), 
              help='Use predefined schema for document type')
@click.option('--schema-file', help='Path to custom JSON schema file')
@click.option('--gpu', is_flag=True, help='Use GPU acceleration if available')
def batch(pdf_directory, output_dir, fields, schema, schema_file, gpu):
    """Extract data from multiple PDF files in a directory"""
    
    try:
        # Initialize extractor
        extractor = PDFExtractor(use_gpu=gpu, use_cpu=not gpu)
        
        # Parse specified fields
        specified_fields = None
        if fields:
            specified_fields = [field.strip() for field in fields.split(',')]
            click.echo(f"🎯 Extracting fields: {specified_fields}")
        
        # Handle JSON schema
        json_schema = None
        if schema_file:
            try:
                with open(schema_file, 'r', encoding='utf-8') as f:
                    json_schema = json.load(f)
                click.echo(f"🔧 Using custom schema from: {schema_file}")
            except Exception as e:
                click.echo(f"❌ Error loading schema file: {e}", err=True)
                sys.exit(1)
        elif schema:
            schemas = get_sample_schemas()
            if schema in schemas:
                json_schema = schemas[schema]
                click.echo(f"🔧 Using predefined {schema} schema")
        
        # Process batch
        click.echo(f"🔄 Processing PDFs in: {pdf_directory}")
        summary = extractor.batch_extract(
            pdf_directory,
            output_directory=output_dir,
            specified_fields=specified_fields,
            json_schema=json_schema
        )
        
        # Display summary
        click.echo(f"\n📋 Batch Processing Summary:")
        click.echo(f"   Total files: {summary['total']}")
        click.echo(f"   Processed: {summary['processed']}")
        click.echo(f"   Failed: {summary['failed']}")
        click.echo(f"   Output directory: {output_dir}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--type', '-t', type=click.Choice(['invoice', 'contract', 'receipt', 'all']), 
              default='all', help='Schema type to display')
def schemas(type):
    """Display available predefined schemas"""
    
    available_schemas = get_sample_schemas()
    
    if type == 'all':
        for schema_name, schema_def in available_schemas.items():
            click.echo(f"\n📋 {schema_name.upper()} Schema:")
            click.echo(json.dumps(schema_def, indent=2))
    else:
        if type in available_schemas:
            click.echo(f"📋 {type.upper()} Schema:")
            click.echo(json.dumps(available_schemas[type], indent=2))
        else:
            click.echo(f"❌ Schema '{type}' not found", err=True)


@cli.command()
def setup():
    """Setup and installation guide"""
    
    click.echo("🚀 PDF Data Extraction Setup Guide")
    click.echo("=" * 40)
    click.echo()
    click.echo("1. Install dependencies:")
    click.echo("   pip install -r requirements.txt")
    click.echo()
    click.echo("2. Basic usage:")
    click.echo("   python cli.py extract your_document.pdf")
    click.echo()
    click.echo("3. Extract specific fields:")
    click.echo("   python cli.py extract document.pdf --fields 'invoice_number,total_amount'")
    click.echo()
    click.echo("4. Use predefined schema:")
    click.echo("   python cli.py extract invoice.pdf --schema invoice")
    click.echo()
    click.echo("5. Batch processing:")
    click.echo("   python cli.py batch ./pdf_folder --output-dir ./results")
    click.echo()
    click.echo("6. View available schemas:")
    click.echo("   python cli.py schemas")
    click.echo()
    click.echo("For more help: python cli.py --help")


if __name__ == '__main__':
    cli()
