"""
Text Extraction Module

Extracts text from PDF, DOCX, and TXT files.
Handles malformed PDFs and various document formats gracefully.
"""

import logging
from typing import Optional, Dict, Tuple
import io
import re

logger = logging.getLogger(__name__)


class TextExtractionError(Exception):
    """Custom exception for text extraction errors"""
    pass


class TextExtractor:
    """
    Extracts text from various document formats (PDF, DOCX, TXT).
    
    Features:
    - PDF text extraction with fallback for scanned documents
    - DOCX extraction preserving structure
    - TXT direct reading
    - Error handling for malformed files
    """
    
    def __init__(self):
        """Initialize text extractor with required libraries."""
        self._pdf_available = False
        self._docx_available = False
        
        # Try importing PDF libraries
        try:
            import PyPDF2
            self._pdf_lib = PyPDF2
            self._pdf_available = True
            logger.info("✅ PyPDF2 library loaded")
        except ImportError:
            try:
                import pdfplumber
                self._pdf_lib = pdfplumber
                self._pdf_available = True
                self._use_pdfplumber = True
                logger.info("✅ pdfplumber library loaded")
            except ImportError:
                logger.warning("⚠️ No PDF library available (install PyPDF2 or pdfplumber)")
        
        # Try importing DOCX library
        try:
            import docx
            self._docx_lib = docx
            self._docx_available = True
            logger.info("✅ python-docx library loaded")
        except ImportError:
            logger.warning("⚠️ python-docx not available")
    
    def extract_from_pdf(self, file_content: bytes, filename: str = "document.pdf") -> str:
        """
        Extract text from PDF file.
        
        Args:
            file_content: Raw PDF file bytes
            filename: Original filename for logging
        
        Returns:
            Extracted text string
            
        Raises:
            TextExtractionError: If extraction fails
        """
        if not self._pdf_available:
            raise TextExtractionError(
                "PDF extraction not available. Please install PyPDF2: pip install PyPDF2"
            )
        
        try:
            text_parts = []
            
            if hasattr(self, '_use_pdfplumber'):
                # Use pdfplumber
                import pdfplumber
                with pdfplumber.open(io.BytesIO(file_content)) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_parts.append(page_text)
            else:
                # Use PyPDF2
                pdf_reader = self._pdf_lib.PdfReader(io.BytesIO(file_content))
                
                if len(pdf_reader.pages) == 0:
                    raise TextExtractionError("PDF has no pages")
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text and page_text.strip():
                            text_parts.append(page_text)
                    except Exception as e:
                        logger.warning(f"⚠️ Could not extract page {page_num + 1}: {e}")
                        continue
            
            if not text_parts:
                raise TextExtractionError(
                    "Could not extract text from PDF. "
                    "It may be a scanned document (image-based) or corrupted."
                )
            
            extracted_text = "\n\n".join(text_parts)
            extracted_text = self._clean_extracted_text(extracted_text)
            
            logger.info(f"✅ Extracted {len(extracted_text)} characters from PDF: {filename}")
            return extracted_text
            
        except Exception as e:
            logger.error(f"❌ PDF extraction failed for {filename}: {e}")
            raise TextExtractionError(f"Failed to extract PDF text: {str(e)}")
    
    def extract_from_docx(self, file_content: bytes, filename: str = "document.docx") -> str:
        """
        Extract text from DOCX file.
        
        Args:
            file_content: Raw DOCX file bytes
            filename: Original filename for logging
        
        Returns:
            Extracted text string
            
        Raises:
            TextExtractionError: If extraction fails
        """
        if not self._docx_available:
            raise TextExtractionError(
                "DOCX extraction not available. Please install python-docx: pip install python-docx"
            )
        
        try:
            doc = self._docx_lib.Document(io.BytesIO(file_content))
            
            text_parts = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        text_parts.append(row_text)
            
            if not text_parts:
                raise TextExtractionError("DOCX appears to be empty")
            
            extracted_text = "\n".join(text_parts)
            extracted_text = self._clean_extracted_text(extracted_text)
            
            logger.info(f"✅ Extracted {len(extracted_text)} characters from DOCX: {filename}")
            return extracted_text
            
        except Exception as e:
            logger.error(f"❌ DOCX extraction failed for {filename}: {e}")
            raise TextExtractionError(f"Failed to extract DOCX text: {str(e)}")
    
    def extract_from_txt(self, file_content: bytes, filename: str = "document.txt") -> str:
        """
        Extract text from TXT file.
        
        Args:
            file_content: Raw TXT file bytes
            filename: Original filename for logging
        
        Returns:
            Extracted text string
        """
        try:
            # Try UTF-8 first
            try:
                text = file_content.decode('utf-8')
            except UnicodeDecodeError:
                # Fallback to latin-1
                text = file_content.decode('latin-1', errors='ignore')
            
            text = self._clean_extracted_text(text)
            
            if not text or len(text.strip()) < 10:
                raise TextExtractionError("TXT file appears to be empty or too short")
            
            logger.info(f"✅ Extracted {len(text)} characters from TXT: {filename}")
            return text
            
        except Exception as e:
            logger.error(f"❌ TXT extraction failed for {filename}: {e}")
            raise TextExtractionError(f"Failed to extract TXT text: {str(e)}")
    
    def extract_text(
        self, 
        file_content: bytes, 
        filename: str,
        file_type: str = "document"
    ) -> str:
        """
        Extract text from file based on extension.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            file_type: Type descriptor for logging
        
        Returns:
            Extracted text string
            
        Raises:
            TextExtractionError: If extraction fails
        """
        from pathlib import Path
        
        file_ext = Path(filename).suffix.lower()
        
        try:
            if file_ext == '.pdf':
                return self.extract_from_pdf(file_content, filename)
            elif file_ext in ['.docx', '.doc']:
                return self.extract_from_docx(file_content, filename)
            elif file_ext == '.txt':
                return self.extract_from_txt(file_content, filename)
            else:
                raise TextExtractionError(f"Unsupported file type: {file_ext}")
                
        except TextExtractionError:
            raise
        except Exception as e:
            logger.error(f"❌ Unexpected error extracting {file_type}: {e}")
            raise TextExtractionError(f"Failed to extract text from {file_type}: {str(e)}")
    
    def process_documents(self, validation_result: Dict) -> Dict:
        """
        Process validated documents and extract text.
        
        Args:
            validation_result: Output from FileUploadHandler.process_upload()
        
        Returns:
            Dictionary with extracted text for SOP and Resume
        """
        result = {
            "sop_text": None,
            "resume_text": None,
            "sop_error": None,
            "resume_error": None
        }
        
        # Extract SOP text
        if validation_result["sop"]["valid"]:
            try:
                if validation_result["sop"]["source"] == "file":
                    result["sop_text"] = self.extract_text(
                        validation_result["sop"]["file_content"],
                        validation_result["sop"]["filename"],
                        "SOP"
                    )
                else:  # text input
                    result["sop_text"] = self._clean_extracted_text(
                        validation_result["sop"]["text_content"]
                    )
            except TextExtractionError as e:
                result["sop_error"] = str(e)
                logger.error(f"❌ SOP extraction failed: {e}")
        else:
            result["sop_error"] = validation_result["sop"]["error"]
        
        # Extract Resume text
        if validation_result["resume"]["valid"]:
            try:
                if validation_result["resume"]["source"] == "file":
                    result["resume_text"] = self.extract_text(
                        validation_result["resume"]["file_content"],
                        validation_result["resume"]["filename"],
                        "Resume"
                    )
                else:  # text input
                    result["resume_text"] = self._clean_extracted_text(
                        validation_result["resume"]["text_content"]
                    )
            except TextExtractionError as e:
                result["resume_error"] = str(e)
                logger.error(f"❌ Resume extraction failed: {e}")
        else:
            result["resume_error"] = validation_result["resume"]["error"]
        
        return result
    
    def _clean_extracted_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw extracted text
        
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove excessive newlines
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        # Remove control characters except newlines and tabs
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t')
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
