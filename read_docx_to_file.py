import sys
from docx import Document

def read_docx(file_path):
    try:
        doc = Document(file_path)
        with open('npd_doc_extracted.txt', 'w', encoding='utf-8') as fw:
            fw.write("--- Paragraphs ---\n")
            for i, para in enumerate(doc.paragraphs):
                if para.text.strip():
                    fw.write(f"{i}: {para.text}\n")
            
            fw.write("\n--- Tables ---\n")
            for i, table in enumerate(doc.tables):
                fw.write(f"Table {i}:\n")
                for j, row in enumerate(table.rows):
                    row_data = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
                    fw.write(f"  Row {j}: {' | '.join(row_data)}\n")
    except Exception as e:
        with open('npd_doc_extracted.txt', 'w', encoding='utf-8') as fw:
            fw.write(f"Error: {e}\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        read_docx(sys.argv[1])
