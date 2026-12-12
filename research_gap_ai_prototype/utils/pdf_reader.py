import fitz


def extract_pdf_text(uploaded_file, max_chars=18000):
    """
    Extract selectable text from a PDF.
    Page markers are retained so the AI can refer to approximate PDF pages.
    """
    pdf_bytes = uploaded_file.getvalue()
    document = fitz.open(stream=pdf_bytes, filetype="pdf")

    page_texts = []
    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text").strip()
        if text:
            page_texts.append(f"\n[PDF PAGE {page_number}]\n{text}")

    document.close()
    full_text = "\n".join(page_texts).strip()

    if not full_text:
        raise ValueError(
            f"No selectable text found in {uploaded_file.name}. "
            "This may be a scanned PDF. OCR support is not included in this first version."
        )

    was_truncated = len(full_text) > max_chars
    if was_truncated:
        full_text = full_text[:max_chars] + "\n\n[TEXT TRUNCATED BY PROTOTYPE LIMIT]"

    return {
        "filename": uploaded_file.name,
        "text": full_text,
        "characters": len(full_text),
        "truncated": was_truncated,
    }
