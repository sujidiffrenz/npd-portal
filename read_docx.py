import sys
from docx import Document

def read_docx(file_path):
    try:
        doc = Document(file_path)
        print("--- Paragraphs ---")
        for i, para in enumerate(doc.paragraphs):
            if para.text.strip():
                print(f"{i}: {para.text}")
        
        print("\n--- Tables ---")
        for i, table in enumerate(doc.tables):
            print(f"Table {i}:")
            for j, row in enumerate(table.rows):
                row_data = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
                print(f"  Row {j}: {' | '.join(row_data)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        read_docx(sys.argv[1])
