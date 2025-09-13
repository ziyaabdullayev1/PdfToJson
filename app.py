"""
Web Interface for PDF Data Extraction
Flask-based web application with file upload and extraction capabilities
"""

import os
import json
import tempfile
import warnings

# Suppress warnings for cleaner production output
warnings.filterwarnings("ignore", category=UserWarning, module="torch")
os.environ['TORCH_CUDA_ARCH_LIST'] = '7.5;8.0;8.6;8.9;9.0'

from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from pathlib import Path
import zipfile
from pdf_extractor import PDFExtractor, get_sample_schemas

app = Flask(__name__)
app.secret_key = 'pdf-extractor-secret-key-change-in-production'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Configure upload folders
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'pdf'}

# Create directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Initialize extractor
extractor = PDFExtractor()


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Main page with upload form"""
    schemas = get_sample_schemas()
    return render_template('index.html', schemas=list(schemas.keys()))


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and extraction"""
    
    if 'file' not in request.files:
        flash('No file selected')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected')
        return redirect(request.url)
    
    if not allowed_file(file.filename):
        flash('Only PDF files are allowed')
        return redirect(request.url)
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Get extraction parameters
        extraction_mode = request.form.get('extraction_mode', 'all')
        schema_type = request.form.get('schema_type', '')
        custom_fields = request.form.get('custom_fields', '')
        
        # Prepare extraction parameters
        specified_fields = None
        json_schema = None
        
        if extraction_mode == 'fields' and custom_fields:
            specified_fields = [field.strip() for field in custom_fields.split(',')]
        elif extraction_mode == 'schema' and schema_type:
            schemas = get_sample_schemas()
            if schema_type in schemas:
                json_schema = schemas[schema_type]
        
        # Extract data
        output_filename = f"{Path(filename).stem}_extracted.json"
        output_filepath = os.path.join(OUTPUT_FOLDER, output_filename)
        
        result = extractor.extract_from_pdf(
            filepath,
            specified_fields=specified_fields,
            json_schema=json_schema,
            output_file=output_filepath
        )
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'data': result,
            'download_url': url_for('download_file', filename=output_filename),
            'filename': output_filename
        })
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(filepath):
            os.remove(filepath)
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/batch_upload', methods=['POST'])
def batch_upload():
    """Handle multiple file upload and batch extraction"""
    
    if 'files[]' not in request.files:
        return jsonify({'success': False, 'error': 'No files selected'}), 400
    
    files = request.files.getlist('files[]')
    
    if not files or all(f.filename == '' for f in files):
        return jsonify({'success': False, 'error': 'No files selected'}), 400
    
    # Validate all files
    for file in files:
        if not allowed_file(file.filename):
            return jsonify({
                'success': False, 
                'error': f'File {file.filename} is not a PDF'
            }), 400
    
    try:
        # Create temporary directory for batch processing
        with tempfile.TemporaryDirectory() as temp_dir:
            # Save all files
            saved_files = []
            for file in files:
                if file.filename != '':
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(temp_dir, filename)
                    file.save(filepath)
                    saved_files.append(filepath)
            
            # Get extraction parameters
            extraction_mode = request.form.get('extraction_mode', 'all')
            schema_type = request.form.get('schema_type', '')
            custom_fields = request.form.get('custom_fields', '')
            
            # Prepare extraction parameters
            specified_fields = None
            json_schema = None
            
            if extraction_mode == 'fields' and custom_fields:
                specified_fields = [field.strip() for field in custom_fields.split(',')]
            elif extraction_mode == 'schema' and schema_type:
                schemas = get_sample_schemas()
                if schema_type in schemas:
                    json_schema = schemas[schema_type]
            
            # Create batch output directory
            batch_output_dir = os.path.join(OUTPUT_FOLDER, 'batch_results')
            
            # Process batch
            summary = extractor.batch_extract(
                temp_dir,
                output_directory=batch_output_dir,
                specified_fields=specified_fields,
                json_schema=json_schema
            )
            
            # Create ZIP file with results
            zip_filename = 'batch_extraction_results.zip'
            zip_filepath = os.path.join(OUTPUT_FOLDER, zip_filename)
            
            with zipfile.ZipFile(zip_filepath, 'w') as zipf:
                for root, dirs, files in os.walk(batch_output_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, batch_output_dir)
                        zipf.write(file_path, arcname)
            
            return jsonify({
                'success': True,
                'summary': summary,
                'download_url': url_for('download_file', filename=zip_filename),
                'filename': zip_filename
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/download/<filename>')
def download_file(filename):
    """Download extracted JSON file"""
    filepath = os.path.join(OUTPUT_FOLDER, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    else:
        flash('File not found')
        return redirect(url_for('index'))


@app.route('/api/schemas')
def api_schemas():
    """API endpoint to get available schemas"""
    return jsonify(get_sample_schemas())


@app.route('/api/schema/<schema_type>')
def api_schema_detail(schema_type):
    """API endpoint to get specific schema"""
    schemas = get_sample_schemas()
    if schema_type in schemas:
        return jsonify(schemas[schema_type])
    else:
        return jsonify({'error': 'Schema not found'}), 404


# Create templates directory and HTML template
def create_templates():
    """Create templates directory and HTML files if they don't exist"""
    templates_dir = 'templates'
    os.makedirs(templates_dir, exist_ok=True)
    
    # Create main template
    template_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF Data Extractor</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .upload-area {
            border: 2px dashed #dee2e6;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            background: #f8f9fa;
            transition: all 0.3s ease;
        }
        .upload-area:hover {
            border-color: #0d6efd;
            background: #e3f2fd;
        }
        .upload-area.dragover {
            border-color: #0d6efd;
            background: #e3f2fd;
        }
        .result-area {
            max-height: 400px;
            overflow-y: auto;
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
        }
        .loading {
            display: none;
        }
    </style>
</head>
<body>
    <div class="container mt-5">
        <div class="row">
            <div class="col-12">
                <h1 class="text-center mb-4">
                    <i class="fas fa-file-pdf text-danger"></i>
                    PDF Data Extractor
                </h1>
                <p class="text-center text-muted">Extract structured data from PDF files using DocStrange AI</p>
            </div>
        </div>

        <!-- Flash messages -->
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                {% for message in messages %}
                    <div class="alert alert-warning alert-dismissible fade show" role="alert">
                        {{ message }}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <div class="row">
            <div class="col-md-8">
                <!-- Single File Upload -->
                <div class="card mb-4">
                    <div class="card-header">
                        <h5><i class="fas fa-upload"></i> Single File Extraction</h5>
                    </div>
                    <div class="card-body">
                        <form id="uploadForm" enctype="multipart/form-data">
                            <div class="upload-area" id="uploadArea">
                                <i class="fas fa-cloud-upload-alt fa-3x text-muted mb-3"></i>
                                <p>Drag & drop your PDF file here or click to browse</p>
                                <input type="file" id="fileInput" name="file" accept=".pdf" class="d-none">
                                <button type="button" class="btn btn-outline-primary" onclick="document.getElementById('fileInput').click()">
                                    Choose File
                                </button>
                            </div>
                            
                            <div class="mt-3">
                                <label class="form-label">Extraction Mode:</label>
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="extraction_mode" id="mode_all" value="all" checked>
                                    <label class="form-check-label" for="mode_all">Extract all available data</label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="extraction_mode" id="mode_schema" value="schema">
                                    <label class="form-check-label" for="mode_schema">Use predefined schema</label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="extraction_mode" id="mode_fields" value="fields">
                                    <label class="form-check-label" for="mode_fields">Extract specific fields</label>
                                </div>
                            </div>

                            <div class="mt-3" id="schema_options" style="display: none;">
                                <label class="form-label">Document Type:</label>
                                <select class="form-select" name="schema_type">
                                    <option value="">Select schema...</option>
                                    {% for schema in schemas %}
                                    <option value="{{ schema }}">{{ schema.title() }}</option>
                                    {% endfor %}
                                </select>
                            </div>

                            <div class="mt-3" id="fields_options" style="display: none;">
                                <label class="form-label">Custom Fields (comma-separated):</label>
                                <input type="text" class="form-control" name="custom_fields" 
                                       placeholder="e.g., invoice_number, total_amount, vendor_name">
                            </div>

                            <button type="submit" class="btn btn-primary mt-3">
                                <i class="fas fa-cogs"></i> Extract Data
                            </button>
                        </form>
                    </div>
                </div>

                <!-- Batch Upload -->
                <div class="card">
                    <div class="card-header">
                        <h5><i class="fas fa-layer-group"></i> Batch Processing</h5>
                    </div>
                    <div class="card-body">
                        <form id="batchForm" enctype="multipart/form-data">
                            <div class="upload-area" id="batchUploadArea">
                                <i class="fas fa-files fa-3x text-muted mb-3"></i>
                                <p>Select multiple PDF files for batch processing</p>
                                <input type="file" id="batchFileInput" name="files[]" accept=".pdf" multiple class="d-none">
                                <button type="button" class="btn btn-outline-success" onclick="document.getElementById('batchFileInput').click()">
                                    Choose Multiple Files
                                </button>
                            </div>
                            
                            <div class="mt-3">
                                <label class="form-label">Extraction Mode:</label>
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="extraction_mode" id="batch_mode_all" value="all" checked>
                                    <label class="form-check-label" for="batch_mode_all">Extract all available data</label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="extraction_mode" id="batch_mode_schema" value="schema">
                                    <label class="form-check-label" for="batch_mode_schema">Use predefined schema</label>
                                </div>
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="extraction_mode" id="batch_mode_fields" value="fields">
                                    <label class="form-check-label" for="batch_mode_fields">Extract specific fields</label>
                                </div>
                            </div>

                            <button type="submit" class="btn btn-success mt-3">
                                <i class="fas fa-cogs"></i> Process Batch
                            </button>
                        </form>
                    </div>
                </div>
            </div>

            <div class="col-md-4">
                <!-- Loading indicator -->
                <div id="loading" class="loading text-center">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Processing...</span>
                    </div>
                    <p class="mt-2">Processing your PDF(s)...</p>
                </div>

                <!-- Results -->
                <div id="results" style="display: none;">
                    <div class="card">
                        <div class="card-header">
                            <h5><i class="fas fa-check-circle text-success"></i> Extraction Results</h5>
                        </div>
                        <div class="card-body">
                            <div id="resultContent" class="result-area"></div>
                            <div id="downloadSection" class="mt-3" style="display: none;">
                                <a id="downloadLink" class="btn btn-primary btn-sm" download>
                                    <i class="fas fa-download"></i> Download JSON
                                </a>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Error display -->
                <div id="error" style="display: none;">
                    <div class="alert alert-danger">
                        <h6><i class="fas fa-exclamation-triangle"></i> Error</h6>
                        <p id="errorMessage"></p>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Handle extraction mode changes
        document.querySelectorAll('input[name="extraction_mode"]').forEach(radio => {
            radio.addEventListener('change', function() {
                const schemaOptions = document.getElementById('schema_options');
                const fieldsOptions = document.getElementById('fields_options');
                
                if (this.value === 'schema') {
                    schemaOptions.style.display = 'block';
                    fieldsOptions.style.display = 'none';
                } else if (this.value === 'fields') {
                    schemaOptions.style.display = 'none';
                    fieldsOptions.style.display = 'block';
                } else {
                    schemaOptions.style.display = 'none';
                    fieldsOptions.style.display = 'none';
                }
            });
        });

        // File upload handling
        document.getElementById('uploadForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const fileInput = document.getElementById('fileInput');
            if (!fileInput.files.length) {
                alert('Please select a PDF file');
                return;
            }

            const formData = new FormData(this);
            uploadFile(formData, '/upload');
        });

        // Batch upload handling
        document.getElementById('batchForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const fileInput = document.getElementById('batchFileInput');
            if (!fileInput.files.length) {
                alert('Please select PDF files');
                return;
            }

            const formData = new FormData(this);
            uploadFile(formData, '/batch_upload');
        });

        function uploadFile(formData, endpoint) {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            document.getElementById('error').style.display = 'none';

            fetch(endpoint, {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('loading').style.display = 'none';
                
                if (data.success) {
                    displayResults(data);
                } else {
                    displayError(data.error);
                }
            })
            .catch(error => {
                document.getElementById('loading').style.display = 'none';
                displayError('Network error: ' + error.message);
            });
        }

        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            const contentDiv = document.getElementById('resultContent');
            const downloadSection = document.getElementById('downloadSection');
            const downloadLink = document.getElementById('downloadLink');

            if (data.summary) {
                // Batch results
                contentDiv.innerHTML = `
                    <h6>Batch Processing Summary:</h6>
                    <p><strong>Total files:</strong> ${data.summary.total}</p>
                    <p><strong>Processed:</strong> ${data.summary.processed}</p>
                    <p><strong>Failed:</strong> ${data.summary.failed}</p>
                `;
            } else {
                // Single file results
                contentDiv.innerHTML = `<pre>${JSON.stringify(data.data, null, 2)}</pre>`;
            }

            downloadLink.href = data.download_url;
            downloadLink.download = data.filename;
            downloadSection.style.display = 'block';
            resultsDiv.style.display = 'block';
        }

        function displayError(message) {
            document.getElementById('errorMessage').textContent = message;
            document.getElementById('error').style.display = 'block';
        }

        // Drag and drop functionality
        function setupDragDrop(uploadArea, fileInput) {
            uploadArea.addEventListener('dragover', function(e) {
                e.preventDefault();
                uploadArea.classList.add('dragover');
            });

            uploadArea.addEventListener('dragleave', function(e) {
                e.preventDefault();
                uploadArea.classList.remove('dragover');
            });

            uploadArea.addEventListener('drop', function(e) {
                e.preventDefault();
                uploadArea.classList.remove('dragover');
                
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    fileInput.files = files;
                }
            });
        }

        setupDragDrop(document.getElementById('uploadArea'), document.getElementById('fileInput'));
        setupDragDrop(document.getElementById('batchUploadArea'), document.getElementById('batchFileInput'));
    </script>
</body>
</html>'''
    
    template_path = os.path.join(templates_dir, 'index.html')
    if not os.path.exists(template_path):
        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(template_content)


if __name__ == '__main__':
    # Create templates on startup
    create_templates()
    
    print("🚀 Starting PDF Data Extractor Web Interface...")
    print("📱 Access the application at: http://localhost:5000")
    print("🛠️ Features available:")
    print("   • Single PDF extraction")
    print("   • Batch processing")
    print("   • Custom schemas")
    print("   • Field-specific extraction")
    app.run(debug=True, host='0.0.0.0', port=5000)
