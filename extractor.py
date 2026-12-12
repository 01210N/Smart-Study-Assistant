import fitz  # PyMuPDF
from pptx import Presentation
import io


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Mengekstrak teks dari file PDF."""
    text_parts = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page_num, page in enumerate(doc, start=1):
            page_text = page.get_text("text").strip()
            if page_text:
                text_parts.append(f"--- Halaman {page_num} ---\n{page_text}")
    return "\n\n".join(text_parts)


def extract_text_from_pptx(file_bytes: bytes) -> str:
    """Mengekstrak teks dari file PowerPoint (.pptx)."""
    text_parts = []
    prs = Presentation(io.BytesIO(file_bytes))
    for slide_num, slide in enumerate(prs.slides, start=1):
        slide_texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    line = paragraph.text.strip()
                    if line:
                        slide_texts.append(line)
            if shape.has_table:
                for row in shape.table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        slide_texts.append(row_text)
        if slide_texts:
            text_parts.append(f"--- Slide {slide_num} ---\n" + "\n".join(slide_texts))
    return "\n\n".join(text_parts)


def extract_content(uploaded_file) -> str:
    """Deteksi ekstensi file dan jalankan ekstraktor yang sesuai."""
    file_bytes = uploaded_file.read()
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif filename.endswith(".pptx"):
        return extract_text_from_pptx(file_bytes)
    else:
        raise ValueError("Format file tidak didukung. Gunakan .pdf atau .pptx")
