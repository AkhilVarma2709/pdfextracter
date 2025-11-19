# Walkthrough

## Overview
Implemented a local PDF extraction and storage service using **FastAPI**, **pdfplumber**, and **SQLAlchemy**.

1. **Database Layer** (`database.py`)
   - SQLite database with two tables: `documents` (metadata) and `extracted_data` (raw text + structured JSON).
2. **Extraction Helper** (`extraction.py`)
   - Opens PDFs with `pdfplumber`, extracts raw text per page.
   - Uses regular expressions to find emails, dates (YYYY‑MM‑DD or DD/MM/YYYY), and monetary amounts ($ or €).
   - Returns a list of dictionaries containing `page_number`, `raw_text`, and `structured_json`.
3. **FastAPI Application** (`main.py`)
   - `/upload/` endpoint validates PDF, saves to `stored_pdfs/`.
   - Stores document metadata in the DB.
   - Runs extraction logic and stores each page's data.
   - Returns JSON with `document_id` and extracted data.
4. **Requirements** (`requirements.txt`)
   - Lists all necessary Python packages.

## Running the Service
```bash
# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn main:app --reload
```

## Testing the Upload
```bash
curl -F "file=@sample.pdf" http://127.0.0.1:8000/upload/
```

Check the SQLite database (`pdf_data.db`) with:
```sql
SELECT * FROM documents;
SELECT * FROM extracted_data;
```

The `structured_json` column contains arrays of detected emails, dates, and amounts for each page.
