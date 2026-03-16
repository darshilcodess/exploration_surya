# Offline OCR Document Digitization System

A production-quality, fully offline OCR system built with **FastAPI** and **Surya OCR**. This system allows you to upload documents (PDF/Images), extract text with high accuracy, and view a reconstructed digital version of the document—all without an internet connection.

## Features

- **Offline Processing**: 100% offline after initial model download.
- **Surya OCR Pipeline**: Uses state-of-the-art Surya models for detection, recognition, layout analysis, and reading order.
- **3-Panel Viewer**:
    1. **Original**: Side-by-side preview of the uploaded file.
    2. **Raw Text**: Plain text extracted from the document.
    3. **Reconstructed**: Digital HTML version preserving headings, paragraphs, and lists.
- **FastAPI Backend**: High-performance asynchronous API.
- **Vanilla Frontend**: No heavy frameworks, just pure HTML5, CSS3, and JavaScript.

## Project Structure

```text
exploration_surya/
├── backend/
│   ├── api_routes.py      # API Endpoints
│   ├── config.py          # Configuration & Settings
│   ├── database.py        # SQLite & SQLAlchemy setup
│   ├── document_processor.py # Processing logic & HTML reconstruction
│   ├── main.py            # Entry point & Lifespan management
│   ├── models.py          # SQLAlchemy Models
│   ├── ocr_service.py     # Surya OCR Model Wrapper
│   ├── schemas.py         # Pydantic Schemas
│   ├── uploads/           # Original uploads storage
│   └── processed/         # Processed assets (if any)
├── frontend/
│   ├── index.html         # Main UI
│   ├── styles.css         # Premium styling
│   └── script.js          # Frontend logic
├── requirements.txt       # Dependencies
└── README.md              # Instructions
```

## Installation

### 1. Prerequisites
- Python 3.9+
- `poppler-utils` (required by `pdf2image` for PDF processing)
    - **Linux**: `sudo apt-get install poppler-utils`
    - **macOS**: `brew install poppler`

### 2. Setup Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Download Surya Models (Internet Required Once)
Surya will automatically download models on the first run. To ensure they are downloaded:
```bash
# This will trigger model downloads for all necessary components
python -c "from surya.model.detection.model import load_model; load_model()"
python -c "from surya.model.recognition.model import load_model; load_model()"
python -c "from surya.model.layout.model import load_model; load_model()"
python -c "from surya.model.ordering.model import load_model; load_model()"
```

## Running the Server

Start the FastAPI server:
```bash
python -m backend.main
```
The server will be available at `http://localhost:8000`.

## Offline Usage

Once the models are downloaded and the environment is set up:
1. Ensure your system stays offline or disable network access.
2. Run the server using the command above.
3. Access the UI through your browser. 
4. All processing (OCR, Layout, Reconstruction) happens locally on your machine.

## Example API Requests

### Upload a Document
```bash
curl -X POST "http://localhost:8000/api/upload" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@/path/to/your/document.pdf"
```

### List Documents
```bash
curl -X GET "http://localhost:8000/api/documents"
```

### Get Document Details
```bash
curl -X GET "http://localhost:8000/api/documents/1"
```

## Key Logic

- **Model Lifecycle**: Models are loaded into memory (CPU or GPU) once during FastAPI startup using the `lifespan` event.
- **HTML Reconstruction**: The `DocumentProcessor` uses Surya's layout analysis to map OCR text blocks to HTML tags (`<h1>`, `<h2>`, `<p>`, `<li>`).
- **Async Processing**: Documents are processed in a background task to keep the API responsive.
