import io
import fitz


def extract_pdf_text(data: bytes) -> str:
    if not data:
        raise ValueError("The PDF file is empty.")
    try:
        with fitz.open(stream=data, filetype="pdf") as document:
            if document.is_encrypted:
                raise ValueError("Password-protected PDFs are not supported.")
            text = "\n".join(page.get_text("text") for page in document)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("The PDF could not be read or may be corrupt.") from exc
    text = " ".join(text.split())
    if len(text) < 40:
        raise ValueError("No readable text was found. Scanned or image-only PDFs are not supported.")
    return text[:30000]
