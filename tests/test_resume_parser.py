import fitz
import pytest
from app.resume_parser import extract_pdf_text


def test_extract_pdf_text():
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Python Developer with SQL experience and a web application project.")
    data = document.tobytes()
    document.close()

    text = extract_pdf_text(data)
    assert "Python" in text
    assert "SQL" in text


def test_reject_empty_pdf_bytes():
    with pytest.raises(ValueError, match="empty"):
        extract_pdf_text(b"")
