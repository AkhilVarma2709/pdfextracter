# PDF Extraction & Database Storage Service

## Overview
This project provides a **local** FastAPI service that accepts PDF uploads, extracts raw text using **pdfplumber**, parses simple entities (emails, dates, monetary amounts) with regular expressions, and stores both the raw and structured data in a **SQLite** database via **SQLAlchemy**.

## Architecture
```
+-------------------+        +-------------------+        +-------------------+
|   FastAPI App    |  -->   |   Extraction      |  -->   |   SQLite DB       |
| (main.py)        |        | (extraction.py)  |        | (database.py)     |
+-------------------+        +-------------------+        +-------------------+
```
* **main.py** – defines the `/upload/` endpoint, saves the PDF, records metadata, calls the extraction helper, and persists results.
* **extraction.py** – opens the PDF with `pdfplumber`, extracts text per page, and runs regex patterns to find:
  * Emails (`[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+`)
  * Dates (`YYYY‑MM‑DD` or `DD/MM/YYYY`)
  * Amounts (`$` or `€` followed by a number)
* **database.py** – SQLAlchemy ORM models:
  * `Document` – stores file metadata.
  * `ExtractedData` – stores per‑page raw text and a JSON column with the extracted entities.

## Setup
```bash
# 1️⃣ Ensure pip is on your PATH (macOS tip)
python3 -m ensurepip --upgrade
python3 -m pip install --upgrade pip

# 2️⃣ Install dependencies
python3 -m pip install -r requirements.txt

# 3️⃣ (Optional) Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Running the Service
```bash
uvicorn main:app --reload
```
The server will be available at `http://127.0.0.1:8000`.

## API Endpoint
### `POST /upload/`
* **Request** – multipart/form‑data with a single field `file` containing a **.pdf** file.
* **Response** – JSON with:
  ```json
  {
    "document_id": <int>,
    "extracted": [
      {
        "page_number": <int>,
        "raw_text": "...",
        "structured_json": {
          "emails": ["example@domain.com"],
          "dates": ["2025-11-19"],
          "amounts": ["$123.45"]
        }
      }
      // …more pages
    ]
  }
  ```
* Errors – `400` if the file is not a PDF, `422` for malformed requests.

## Testing the Upload
### cURL
```bash
curl -X POST -F "file=@/full/path/to/sample.pdf" http://127.0.0.1:8000/upload/
```
### Swagger UI
Open `http://127.0.0.1:8000/docs`, click **Try it out**, select a PDF, and execute.

## Database Schema
| Table | Columns |
|-------|---------|
| `documents` | `id` (PK), `filename`, `filepath`, `file_size`, `upload_date` |
| `extracted_data` | `id` (PK), `document_id` (FK → documents.id), `page_number`, `raw_text`, `structured_json` |

The SQLite file `pdf_data.db` is created automatically in the project root.

## Extending the Service
* Add more regex patterns or a custom parser in `extraction.py`.
* Switch to a different DB engine by changing the `engine` URL in `database.py`.
* Add authentication, rate‑limiting, or async processing as needed.

---
*All code includes inline comments explaining the regex logic and database interactions.*
