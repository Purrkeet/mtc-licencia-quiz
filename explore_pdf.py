import fitz  # PyMuPDF

def explore_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    with open("pdf_sample.txt", "w", encoding="utf-8") as f:
        for page_num in range(min(5, len(doc))):
            page = doc[page_num]
            f.write(f"\n--- Page {page_num + 1} ---\n")
            f.write(page.get_text())
            
            image_list = page.get_images(full=True)
            f.write(f"\n[Images on page {page_num + 1}: {len(image_list)}]\n")
            
            # Also try getting text blocks
            f.write("\n--- Blocks ---\n")
            blocks = page.get_text("blocks")
            for block in blocks:
                # Block format: (x0, y0, x1, y1, "lines in block", block_no, block_type)
                f.write(f"{block[4]}")
            f.write("\n==========================\n")

if __name__ == "__main__":
    pdf_file = "Balotario de preguntas para examen de clase A, categoría I..pdf"
    explore_pdf(pdf_file)
