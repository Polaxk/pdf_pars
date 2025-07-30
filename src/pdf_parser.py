"""PDF text extraction using Docling"""
from docling.document_converter import DocumentConverter
from typing import Optional
import os


class PDFParser:
    def __init__(self):
        self.converter = DocumentConverter()
    
    def extract_text(self, pdf_path: str) -> Optional[str]:
        """Extract text from PDF using Docling"""
        try:
            if not os.path.exists(pdf_path):
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
            print(f"Extracting text from: {pdf_path}")
            result = self.converter.convert(pdf_path)
            cv_text = result.document.export_to_markdown()
            
            return cv_text
            
        except Exception as e:
            print(f"Error extracting PDF: {e}")
            return None
    
    def save_extracted_text(self, text: str, output_path: str) -> bool:
        """Save extracted text to file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("\n\nMarkdown Conversion:\n")
                f.write(text)
            return True
        except Exception as e:
            print(f"Error saving text: {e}")
            return False