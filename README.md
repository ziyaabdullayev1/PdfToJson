# PDF Data Extractor

A powerful Python application that extracts structured data from PDF files and converts it to JSON format using **DocStrange** AI technology.

## 🚀 Features

- **Single PDF Processing**: Extract data from individual PDF files
- **Batch Processing**: Process multiple PDFs simultaneously
- **Custom Schemas**: Define your own JSON schemas for structured output
- **Predefined Templates**: Built-in schemas for invoices, contracts, and receipts
- **Field-Specific Extraction**: Extract only the fields you need
- **Multiple Interfaces**: Command-line tool and web interface
- **GPU Acceleration**: Optional GPU support for faster processing

## 📦 Installation

1. **Clone or download this project**
```bash
git clone <repository-url>
cd pdfextract
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Verify installation**
```bash
python pdf_extractor.py
```

## 🔧 Usage

### Command Line Interface

#### Basic extraction
```bash
python cli.py extract document.pdf
```

#### Extract specific fields
```bash
python cli.py extract invoice.pdf --fields "invoice_number,total_amount,vendor_name"
```

#### Use predefined schema
```bash
python cli.py extract invoice.pdf --schema invoice --output extracted_data.json
```

#### Batch processing
```bash
python cli.py batch ./pdf_folder --output-dir ./results
```

#### View available schemas
```bash
python cli.py schemas
python cli.py schemas --type invoice
```

#### Setup guide
```bash
python cli.py setup
```

### Web Interface

1. **Start the web server**
```bash
python app.py
```

2. **Open your browser**
Navigate to: `http://localhost:5000`

3. **Upload and process**
- Single file upload with drag & drop
- Batch processing for multiple files
- Real-time results display
- Download extracted JSON files

### Python API

```python
from pdf_extractor import PDFExtractor, get_sample_schemas

# Initialize extractor
extractor = PDFExtractor()

# Basic extraction
result = extractor.extract_from_pdf("document.pdf")

# Extract specific fields
result = extractor.extract_from_pdf(
    "invoice.pdf",
    specified_fields=["invoice_number", "total_amount"]
)

# Use predefined schema
schemas = get_sample_schemas()
result = extractor.extract_from_pdf(
    "invoice.pdf",
    json_schema=schemas['invoice']
)

# Batch processing
summary = extractor.batch_extract(
    "pdf_folder/",
    output_directory="results/"
)
```

## 📋 Predefined Schemas

### Invoice Schema
```json
{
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
}
```

### Contract Schema
```json
{
  "contract_number": "string",
  "parties": ["string"],
  "contract_date": "string",
  "start_date": "string",
  "end_date": "string",
  "total_value": "number",
  "currency": "string",
  "terms": ["string"],
  "signatures": ["string"]
}
```

### Receipt Schema
```json
{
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
```

## 🛠️ Configuration Options

### GPU Acceleration
```python
# Enable GPU processing (requires CUDA)
extractor = PDFExtractor(use_gpu=True)
```

### Custom Schemas
```python
custom_schema = {
    "document_type": "string",
    "key_data": {
        "field1": "string",
        "field2": "number",
        "field3": ["string"]
    }
}

result = extractor.extract_from_pdf(
    "document.pdf",
    json_schema=custom_schema
)
```

## 📁 Project Structure

```
pdfextract/
├── pdf_extractor.py      # Main extraction module
├── cli.py                # Command-line interface
├── app.py                # Web interface
├── example_usage.py      # Usage examples
├── requirements.txt      # Dependencies
├── README.md            # This file
├── uploads/             # Uploaded files (created automatically)
├── output/              # Extraction results (created automatically)
└── templates/           # Web interface templates (created automatically)
```

## 🔍 Examples

### Single File Extraction
```bash
# Extract all data
python cli.py extract sample_invoice.pdf

# Extract specific fields with pretty output
python cli.py extract sample_invoice.pdf \
  --fields "invoice_number,total_amount,vendor_name" \
  --pretty

# Use invoice schema
python cli.py extract sample_invoice.pdf \
  --schema invoice \
  --output invoice_data.json
```

### Batch Processing
```bash
# Process all PDFs in a folder
python cli.py batch ./invoices_folder \
  --output-dir ./extracted_data \
  --schema invoice

# Process with specific fields
python cli.py batch ./contracts_folder \
  --fields "contract_number,parties,total_value" \
  --output-dir ./contract_data
```

### Web Interface Features
- **Drag & Drop**: Easy file upload
- **Real-time Processing**: Live progress updates
- **Multiple Modes**: All data, specific fields, or schema-based
- **Batch Support**: Process multiple files at once
- **Download Results**: Get JSON files or ZIP archives

## 🚨 Error Handling

The application includes comprehensive error handling for:
- Invalid PDF files
- Missing files or directories
- Network connectivity issues
- Processing failures
- Schema validation errors

## 🔧 Troubleshooting

### Common Issues

1. **DocStrange installation fails**
   ```bash
   pip install --upgrade pip
   pip install docstrange
   ```

2. **GPU acceleration not working**
   - Ensure CUDA is installed
   - Check GPU compatibility
   - Fall back to CPU processing

3. **PDF processing fails**
   - Verify PDF is not corrupted
   - Check file permissions
   - Try with a different PDF

4. **Web interface not accessible**
   - Check if port 5000 is available
   - Try a different port: `python app.py --port 8080`
   - Verify firewall settings

## 📈 Performance Tips

- Use GPU acceleration for large batches
- Process similar document types together
- Use specific field extraction for faster results
- Consider file size limits (50MB max for web interface)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source. Please check the license file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review example usage
3. Use `python cli.py setup` for setup help
4. Create an issue in the repository

## 🔮 Future Enhancements

- [ ] Support for more document types
- [ ] OCR improvements for scanned PDFs
- [ ] API endpoints for integration
- [ ] Docker containerization
- [ ] Cloud deployment options
- [ ] Advanced schema validation
- [ ] Real-time processing monitoring

---

**Powered by DocStrange AI** 🚀

Extract structured data from any PDF with ease!
