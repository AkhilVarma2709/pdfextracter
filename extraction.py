import re
import json
import pdfplumber
from typing import List, Dict

def extract_entities(text: str) -> Dict[str, List[str]]:
    """Extract simple entities from a block of text.
    Returns a dictionary with keys 'emails', 'dates', 'amounts'.
    """
    # Email regex pattern
    email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    # Date patterns: YYYY-MM-DD and DD/MM/YYYY
    date_pattern = r"\b(?:\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})\b"
    # Amount pattern: currency symbol ($ or €) optionally followed by space and number
    amount_pattern = r"(?:\$|€)\s?\d+(?:[.,]\d{2})?"

    emails = re.findall(email_pattern, text)
    dates = re.findall(date_pattern, text)
    amounts = re.findall(amount_pattern, text)
    return {
        "emails": list(set(emails)),
        "dates": list(set(dates)),
        "amounts": list(set(amounts)),
    }

def extract_pdf(pdf_path: str) -> List[Dict]:
    """Open a PDF with pdfplumber, extract raw text per page and
    run simple regex extraction. Returns a list of dictionaries, one per page.
    Each dict contains: page_number, raw_text, structured_json.
    """
    results = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            raw_text = page.extract_text() or ""
            structured = extract_entities(raw_text)
            results.append({
                "page_number": i,
                "raw_text": raw_text,
                "structured_json": structured,
            })
    return results
