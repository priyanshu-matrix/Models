"""
Lightweight OCR Engine for Invoice Processing
Uses EasyOCR for text extraction from invoice images/PDFs
"""

import easyocr
import cv2
import numpy as np
from PIL import Image
import pdf2image
from pathlib import Path
from typing import List, Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InvoiceOCR:
    """Lightweight OCR engine for extracting text from invoices"""
    
    def __init__(self, languages: List[str] = ['en'], gpu: bool = False):
        """
        Initialize OCR engine
        
        Args:
            languages: List of languages to recognize (default: ['en'])
            gpu: Whether to use GPU acceleration (default: False for lightweight)
        """
        logger.info(f"Initializing OCR engine with languages: {languages}")
        self.reader = easyocr.Reader(languages, gpu=gpu)
        
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply adaptive thresholding
        processed = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Denoise
        processed = cv2.fastNlMeansDenoising(processed, None, 10, 7, 21)
        
        return processed
    
    def extract_text_from_image(self, image_path: str, preprocess: bool = True) -> Dict:
        """
        Extract text from image file
        
        Args:
            image_path: Path to image file
            preprocess: Whether to preprocess the image
            
        Returns:
            Dictionary containing extracted text and bounding boxes
        """
        logger.info(f"Processing image: {image_path}")
        
        # Read image
        image = cv2.imread(image_path)
        
        if image is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Preprocess if requested
        if preprocess:
            image = self.preprocess_image(image)
        
        # Perform OCR
        results = self.reader.readtext(image)
        
        # Format results
        extracted_data = {
            'text': [],
            'bounding_boxes': [],
            'confidence': []
        }
        
        for (bbox, text, conf) in results:
            extracted_data['text'].append(text)
            extracted_data['bounding_boxes'].append(bbox)
            extracted_data['confidence'].append(conf)
        
        # Join all text
        full_text = '\n'.join(extracted_data['text'])
        extracted_data['full_text'] = full_text
        
        logger.info(f"Extracted {len(extracted_data['text'])} text blocks")
        
        return extracted_data
    
    def extract_text_from_pdf(self, pdf_path: str, dpi: int = 200) -> Dict:
        """
        Extract text from PDF file
        
        Args:
            pdf_path: Path to PDF file
            dpi: DPI for PDF to image conversion
            
        Returns:
            Dictionary containing extracted text from all pages
        """
        logger.info(f"Processing PDF: {pdf_path}")
        
        # Convert PDF to images
        images = pdf2image.convert_from_path(pdf_path, dpi=dpi)
        
        all_pages_data = []
        
        for i, image in enumerate(images):
            logger.info(f"Processing page {i+1}/{len(images)}")
            
            # Convert PIL image to numpy array
            image_np = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Preprocess
            processed = self.preprocess_image(image_np)
            
            # Perform OCR
            results = self.reader.readtext(processed)
            
            page_data = {
                'page_number': i + 1,
                'text': [],
                'bounding_boxes': [],
                'confidence': []
            }
            
            for (bbox, text, conf) in results:
                page_data['text'].append(text)
                page_data['bounding_boxes'].append(bbox)
                page_data['confidence'].append(conf)
            
            page_data['full_text'] = '\n'.join(page_data['text'])
            all_pages_data.append(page_data)
        
        # Combine all pages
        combined_text = '\n\n'.join([page['full_text'] for page in all_pages_data])
        
        result = {
            'pages': all_pages_data,
            'full_text': combined_text,
            'total_pages': len(images)
        }
        
        logger.info(f"Completed processing {len(images)} pages")
        
        return result
    
    def extract_text(self, file_path: str) -> Dict:
        """
        Extract text from file (auto-detect PDF or image)
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary containing extracted text
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Check file extension
        extension = file_path.suffix.lower()
        
        if extension == '.pdf':
            return self.extract_text_from_pdf(str(file_path))
        elif extension in ['.jpg', '.jpeg', '.png', '.tiff', '.bmp']:
            return self.extract_text_from_image(str(file_path))
        else:
            raise ValueError(f"Unsupported file format: {extension}")


if __name__ == "__main__":
    # Example usage
    ocr = InvoiceOCR(languages=['en'], gpu=False)
    
    # Test with an image
    # result = ocr.extract_text("path/to/invoice.pdf")
    # print(result['full_text'])
