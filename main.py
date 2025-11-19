from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from datetime import datetime
from typing import List

from database import SessionLocal, init_db, Document, ExtractedData
from extraction import extract_pdf

app = FastAPI()

# Ensure the upload directory exists
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "stored_pdfs")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize the database tables
init_db()

@app.post("/upload/")
async def upload_pdf(file: UploadFile = File(...)):
    # Validate file extension
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    # Save file to disk
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    file_size = os.path.getsize(file_path)

    # Create DB session
    db = SessionLocal()
    try:
        # Store document metadata
        doc = Document(
            filename=file.filename,
            filepath=file_path,
            file_size=file_size,
            upload_date=datetime.utcnow()
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # Extract PDF content and entities
        extracted_pages = extract_pdf(file_path)
        for page_data in extracted_pages:
            extracted = ExtractedData(
                document_id=doc.id,
                page_number=page_data["page_number"],
                raw_text=page_data["raw_text"],
                structured_json=page_data["structured_json"]
            )
            db.add(extracted)
        db.commit()

        # Prepare response data
        response_data = {
            "document_id": doc.id,
            "extracted": extracted_pages
        }
        return JSONResponse(content=response_data)
    finally:
        db.close()
