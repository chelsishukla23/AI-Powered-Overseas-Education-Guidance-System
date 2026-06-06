"""
File Upload Handler

Validates and processes document uploads (SOP and Resume)
Supports: PDF, DOCX, TXT formats
"""

import logging
from typing import Optional, Dict, Tuple
from pathlib import Path
import io

logger = logging.getLogger(__name__)

# Configuration
MAX_FILE_SIZE_MB = 10
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.doc'}
MIN_FILE_SIZE_BYTES = 100  # Minimum file size to consider valid


class FileValidationError(Exception):
    """Custom exception for file validation errors"""
    pass


class FileUploadHandler:
    """
    Handles file upload validation and processing for SOP and Resume documents.
    
    Validates:
    - File type (PDF, DOCX, TXT)
    - File size (not too large, not empty)
    - Content presence
    """
    
    def __init__(self, max_size_mb: int = MAX_FILE_SIZE_MB):
        """
        Initialize file handler with configuration.
        
        Args:
            max_size_mb: Maximum allowed file size in megabytes
        """
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.allowed_extensions = ALLOWED_EXTENSIONS
    
    def validate_file(
        self, 
        file_content: bytes, 
        filename: str,
        file_type: str = "document"
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate uploaded file for size, type, and basic content.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            file_type: Type descriptor (e.g., "SOP", "Resume")
        
        Returns:
            Tuple of (is_valid, error_message)
            
        Raises:
            FileValidationError: If validation fails
        """
        try:
            # Check if file is empty
            if not file_content or len(file_content) == 0:
                return False, f"{file_type} file is empty"
            
            # Check minimum size
            if len(file_content) < MIN_FILE_SIZE_BYTES:
                return False, f"{file_type} file is too small (minimum {MIN_FILE_SIZE_BYTES} bytes)"
            
            # Check maximum size
            if len(file_content) > self.max_size_bytes:
                size_mb = len(file_content) / (1024 * 1024)
                return False, f"{file_type} file is too large ({size_mb:.1f}MB, maximum {self.max_size_bytes / (1024 * 1024)}MB)"
            
            # Check file extension
            file_ext = Path(filename).suffix.lower()
            if file_ext not in self.allowed_extensions:
                return False, f"Invalid file type '{file_ext}'. Allowed types: {', '.join(self.allowed_extensions)}"
            
            logger.info(f"✅ {file_type} file validated: {filename} ({len(file_content)} bytes)")
            return True, None
            
        except Exception as e:
            logger.error(f"❌ Error validating {file_type} file: {e}")
            return False, f"File validation error: {str(e)}"
    
    def validate_text_input(self, text: str, text_type: str = "text") -> Tuple[bool, Optional[str]]:
        """
        Validate pasted text input.
        
        Args:
            text: Raw text content
            text_type: Type descriptor (e.g., "SOP", "Resume")
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            if not text or len(text.strip()) == 0:
                return False, f"{text_type} text is empty"
            
            if len(text.strip()) < 50:
                return False, f"{text_type} text is too short (minimum 50 characters)"
            
            if len(text) > 100000:  # ~100KB text limit
                return False, f"{text_type} text is too long (maximum 100,000 characters)"
            
            logger.info(f"✅ {text_type} text validated: {len(text)} characters")
            return True, None
            
        except Exception as e:
            logger.error(f"❌ Error validating {text_type} text: {e}")
            return False, f"Text validation error: {str(e)}"
    
    def process_upload(
        self,
        sop_file: Optional[bytes] = None,
        sop_filename: Optional[str] = None,
        sop_text: Optional[str] = None,
        resume_file: Optional[bytes] = None,
        resume_filename: Optional[str] = None,
        resume_text: Optional[str] = None
    ) -> Dict:
        """
        Process SOP and Resume uploads with validation.
        
        Args:
            sop_file: SOP file bytes (optional)
            sop_filename: SOP filename (optional)
            sop_text: Pasted SOP text (optional)
            resume_file: Resume file bytes (optional)
            resume_filename: Resume filename (optional)
            resume_text: Pasted resume text (optional)
        
        Returns:
            Dictionary with validation results and file information
            
        Raises:
            FileValidationError: If validation fails
        """
        result = {
            "sop": {"valid": False, "source": None, "error": None},
            "resume": {"valid": False, "source": None, "error": None}
        }
        
        # Validate SOP
        if sop_file and sop_filename:
            is_valid, error = self.validate_file(sop_file, sop_filename, "SOP")
            result["sop"]["valid"] = is_valid
            result["sop"]["source"] = "file"
            result["sop"]["filename"] = sop_filename
            result["sop"]["file_content"] = sop_file if is_valid else None
            result["sop"]["error"] = error
        elif sop_text:
            is_valid, error = self.validate_text_input(sop_text, "SOP")
            result["sop"]["valid"] = is_valid
            result["sop"]["source"] = "text"
            result["sop"]["text_content"] = sop_text if is_valid else None
            result["sop"]["error"] = error
        else:
            result["sop"]["error"] = "No SOP provided (file or text required)"
        
        # Validate Resume
        if resume_file and resume_filename:
            is_valid, error = self.validate_file(resume_file, resume_filename, "Resume")
            result["resume"]["valid"] = is_valid
            result["resume"]["source"] = "file"
            result["resume"]["filename"] = resume_filename
            result["resume"]["file_content"] = resume_file if is_valid else None
            result["resume"]["error"] = error
        elif resume_text:
            is_valid, error = self.validate_text_input(resume_text, "Resume")
            result["resume"]["valid"] = is_valid
            result["resume"]["source"] = "text"
            result["resume"]["text_content"] = resume_text if is_valid else None
            result["resume"]["error"] = error
        else:
            result["resume"]["error"] = "No Resume provided (file or text required)"
        
        return result
