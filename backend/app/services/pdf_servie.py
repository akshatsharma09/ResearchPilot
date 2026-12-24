import fitz

def extract_pdf_content(file_bytes: bytes):
    """
    Extract text and metadata from a PDF.
    Preserves original page numbers.
    """

    try:
        document=fitz.open(
            stream=file_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            raise ValueError("Password-protected PDFs are not supported.")

        metadata=document.metadata or {}

        pages=[]

        for page_number, page in enumerate(document, start=1):
            text=page.get_text("text",sort=True)

            pages.append({
                "page_number":page_number,
                "text":text.strip(),
                "character_count":len(text.strip())
            })

        result={
            "title": metadata.get("title") or "Unknown Title",
            "author": metadata.get("author") or "Unknown Author",
            "subject": metadata.get("subject") or "",
            "page_count":len(document),
            "total_characters":sum(
                page["character_count"] for page in pages
            ),
            "pages":pages
        }

        document.close()

        return result

    except fitz.FileDataError as error:
        raise ValueError("Invalid or corrupted PDF file.") from error