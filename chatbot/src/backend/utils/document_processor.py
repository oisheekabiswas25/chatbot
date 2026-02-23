"""Document processor for handling file uploads and text extraction"""
import os
from werkzeug.utils import secure_filename
from typing import Optional
import re

# Try importing document processing libraries
try:
    import PyPDF2
    HAS_PDF = True
except ImportError:
    HAS_PDF = False

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import openpyxl
    HAS_EXCEL = True
except ImportError:
    HAS_EXCEL = False


class DocumentProcessor:
    """Handles document upload and text extraction"""
    
    def __init__(self):
        self.documents = []
        self.current_document = None
        
    def allowed_file(self, filename: str, allowed_extensions: set) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        if not HAS_PDF:
            return "Error: PyPDF2 not installed. Please install: pip install PyPDF2"
        
        try:
            text = []
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text.append(page.extract_text())
            return '\n'.join(text)
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        if not HAS_DOCX:
            return "Error: python-docx not installed. Please install: pip install python-docx"
        
        try:
            doc = Document(file_path)
            text = [paragraph.text for paragraph in doc.paragraphs]
            return '\n'.join(text)
        except Exception as e:
            return f"Error extracting DOCX: {str(e)}"
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                return f"Error reading TXT file: {str(e)}"
        except Exception as e:
            return f"Error extracting TXT: {str(e)}"
    
    def extract_text_from_excel(self, file_path: str) -> str:
        """Extract text from Excel file"""
        if not HAS_EXCEL:
            return "Error: openpyxl not installed. Please install: pip install openpyxl"
        
        try:
            workbook = openpyxl.load_workbook(file_path)
            text = []
            for sheet in workbook.worksheets:
                text.append(f"Sheet: {sheet.title}")
                for row in sheet.iter_rows(values_only=True):
                    row_text = '\t'.join([str(cell) if cell is not None else '' for cell in row])
                    if row_text.strip():
                        text.append(row_text)
            return '\n'.join(text)
        except Exception as e:
            return f"Error extracting Excel: {str(e)}"
    
    def process_document(self, file_path: str, filename: str) -> Optional[dict]:
        """Process uploaded document and extract text"""
        extension = filename.rsplit('.', 1)[1].lower()
        
        # Extract text based on file type
        if extension == 'pdf':
            text = self.extract_text_from_pdf(file_path)
        elif extension == 'docx':
            text = self.extract_text_from_docx(file_path)
        elif extension == 'txt':
            text = self.extract_text_from_txt(file_path)
        elif extension in ['xlsx', 'xls']:
            text = self.extract_text_from_excel(file_path)
        else:
            return None
        
        # Store document
        document = {
            'filename': filename,
            'filepath': file_path,
            'text': text,
            'extension': extension
        }
        
        self.current_document = document
        self.documents.append(document)
        
        return document
    
    def get_current_document_text(self) -> str:
        """Get text from current document"""
        if self.current_document:
            return self.current_document.get('text', '')
        return ''
    
    def clear_documents(self):
        """Clear all processed documents"""
        self.documents = []
        self.current_document = None


# Global instance
document_processor = DocumentProcessor()
