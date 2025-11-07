"""
Invoice Classification and Information Extraction Model
Extracts structured data from invoice text
"""

import re
from datetime import datetime
from typing import Dict, List, Optional, Any
import json
from dataclasses import dataclass, asdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LineItem:
    """Represents a line item in an invoice"""
    product_name: str
    quantity: float
    unit_cost: float


@dataclass
class InvoiceData:
    """Structured invoice data"""
    invoice_id: Optional[str] = None
    order_id: Optional[str] = None
    customer_name: Optional[str] = None
    extracted_vendor_name: Optional[str] = None
    canonical_vendor_id: Optional[str] = None
    ship_to_address: Optional[str] = None
    date: Optional[str] = None
    ship_mode: Optional[str] = None
    description: Optional[str] = None
    line_items: List[LineItem] = None
    extracted_currency: Optional[str] = None
    currency: Optional[str] = None
    sub_total: Optional[float] = None
    discount: Optional[float] = None
    shipping_fee: Optional[float] = None
    total_amount_payable: Optional[float] = None
    human_verification_required: bool = False
    human_verification_reason: Optional[str] = None
    status: str = "processing"
    pdf_path: Optional[str] = None
    task_id: Optional[str] = None
    file_link: Optional[str] = None
    auth_email: Optional[str] = None
    
    def __post_init__(self):
        if self.line_items is None:
            self.line_items = []


class InvoiceClassifier:
    """Classifier for extracting structured data from invoice text"""
    
    # Currency mappings
    CURRENCY_MAP = {
        '₹': 'INR',
        'Rs': 'INR',
        'Rs.': 'INR',
        '$': 'USD',
        '€': 'EUR',
        '£': 'GBP',
        '¥': 'JPY',
    }
    
    # Common vendor database (can be extended)
    VENDOR_DATABASE = {
        'add company name': 'VEND_0006',
        'acme corp': 'VEND_0001',
        'global supplies': 'VEND_0002',
    }
    
    def __init__(self):
        """Initialize the classifier"""
        logger.info("Initializing Invoice Classifier")
        
    def extract_invoice_id(self, text: str) -> Optional[str]:
        """Extract invoice ID from text"""
        # Patterns for invoice ID
        patterns = [
            r'Invoice\s*(?:No\.?|Number|#)?\s*:?\s*([A-Z0-9\-/]+)',
            r'Invoice\s+([A-Z0-9\-/]+)',
            r'INV[:\s]*([A-Z0-9\-/]+)',
            r'Bill\s*(?:No\.?|Number)?\s*:?\s*([A-Z0-9\-/]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def extract_order_id(self, text: str) -> Optional[str]:
        """Extract order ID from text"""
        patterns = [
            r'Order\s*(?:No\.?|Number|ID|#)?\s*:?\s*([A-Z0-9\-/]+)',
            r'P\.?O\.?\s*(?:No\.?|Number)?\s*:?\s*([A-Z0-9\-/]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def extract_date(self, text: str) -> Optional[str]:
        """Extract invoice date from text"""
        # Various date patterns
        patterns = [
            r'Date\s*:?\s*(\d{4}-\d{2}-\d{2})',
            r'Date\s*:?\s*(\d{2}[-/]\d{2}[-/]\d{4})',
            r'Date\s*:?\s*(\d{2}\s+[A-Za-z]+\s+\d{4})',
            r'Invoice\s+Date\s*:?\s*(\d{4}-\d{2}-\d{2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                # Try to parse and standardize to YYYY-MM-DD
                try:
                    # Handle different date formats
                    for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y', '%d %B %Y', '%d %b %Y']:
                        try:
                            dt = datetime.strptime(date_str, fmt)
                            return dt.strftime('%Y-%m-%d')
                        except:
                            continue
                    return date_str
                except:
                    return date_str
        
        return None
    
    def extract_vendor_name(self, text: str) -> Optional[str]:
        """Extract vendor/company name from text"""
        # Usually at the top of the invoice
        lines = text.split('\n')
        
        # Look for company name patterns
        for i, line in enumerate(lines[:10]):  # Check first 10 lines
            line = line.strip()
            
            # Skip common non-company text
            if any(word in line.lower() for word in ['invoice', 'bill', 'tax', 'gst']):
                continue
            
            # Company name is usually in caps or has specific keywords
            if line.isupper() and len(line) > 3:
                return line
            
            if re.search(r'\b(Ltd|Limited|Corp|Corporation|Inc|LLC|Pvt)\b', line, re.IGNORECASE):
                return line
        
        # Fallback: look for "From:" or "Vendor:"
        patterns = [
            r'From\s*:?\s*(.+)',
            r'Vendor\s*:?\s*(.+)',
            r'Company\s*:?\s*(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip().split('\n')[0]
        
        return None
    
    def extract_customer_name(self, text: str) -> Optional[str]:
        """Extract customer name from text"""
        patterns = [
            r'Bill\s+To\s*:?\s*(.+)',
            r'Customer\s*:?\s*(.+)',
            r'To\s*:?\s*([A-Za-z\s]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip().split('\n')[0]
        
        return None
    
    def extract_shipping_info(self, text: str) -> Dict[str, Optional[str]]:
        """Extract shipping information"""
        ship_mode = None
        ship_address = None
        
        # Ship mode
        patterns = [
            r'Ship\s+(?:Via|Mode)\s*:?\s*(.+)',
            r'Shipping\s+Method\s*:?\s*(.+)',
            r'Transport(?:ation)?\s*:?\s*(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                ship_mode = match.group(1).strip().split('\n')[0]
                break
        
        # Ship address
        ship_patterns = [
            r'Ship\s+To\s*:?\s*(.+?)(?:\n\n|Total|Subtotal)',
            r'Shipping\s+Address\s*:?\s*(.+?)(?:\n\n|Total|Subtotal)',
        ]
        
        for pattern in ship_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                ship_address = match.group(1).strip()
                break
        
        return {'ship_mode': ship_mode, 'ship_address': ship_address}
    
    def extract_currency(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """Extract currency symbol and code"""
        for symbol, code in self.CURRENCY_MAP.items():
            if symbol in text:
                return symbol, code
        
        return None, None
    
    def extract_amounts(self, text: str) -> Dict[str, Optional[float]]:
        """Extract monetary amounts from text"""
        amounts = {
            'sub_total': None,
            'discount': None,
            'shipping_fee': None,
            'total_amount_payable': None,
        }
        
        # Remove currency symbols for easier parsing
        clean_text = text
        for symbol in self.CURRENCY_MAP.keys():
            clean_text = clean_text.replace(symbol, '')
        
        # Extract amounts
        patterns = {
            'sub_total': [
                r'Sub\s*Total\s*:?\s*([0-9,]+\.?\d*)',
                r'Subtotal\s*:?\s*([0-9,]+\.?\d*)',
            ],
            'discount': [
                r'Discount\s*:?\s*([0-9,]+\.?\d*)',
            ],
            'shipping_fee': [
                r'Shipping\s*(?:Fee|Charge|Cost)?\s*:?\s*([0-9,]+\.?\d*)',
                r'Freight\s*:?\s*([0-9,]+\.?\d*)',
            ],
            'total_amount_payable': [
                r'Total\s*(?:Amount)?(?:Payable)?\s*:?\s*([0-9,]+\.?\d*)',
                r'Grand\s*Total\s*:?\s*([0-9,]+\.?\d*)',
                r'Amount\s*Due\s*:?\s*([0-9,]+\.?\d*)',
            ],
        }
        
        for key, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, clean_text, re.IGNORECASE)
                if match:
                    amount_str = match.group(1).replace(',', '')
                    try:
                        amounts[key] = float(amount_str)
                        break
                    except:
                        pass
        
        return amounts
    
    def extract_line_items(self, text: str) -> List[LineItem]:
        """Extract line items from invoice text"""
        line_items = []
        
        # Look for table-like structures
        lines = text.split('\n')
        
        # Patterns for line items
        # Format: Description Quantity Unit Price
        pattern = r'(.+?)\s+(\d+(?:\.\d+)?)\s+([0-9,]+\.?\d*)'
        
        for line in lines:
            # Skip headers
            if any(header in line.lower() for header in ['description', 'quantity', 'price', 'amount', 'item']):
                continue
            
            match = re.search(pattern, line)
            if match:
                try:
                    product_name = match.group(1).strip()
                    quantity = float(match.group(2))
                    unit_cost = float(match.group(3).replace(',', ''))
                    
                    if len(product_name) > 2:  # Avoid false matches
                        line_items.append(LineItem(
                            product_name=product_name,
                            quantity=quantity,
                            unit_cost=unit_cost
                        ))
                except:
                    pass
        
        return line_items
    
    def get_canonical_vendor_id(self, vendor_name: str) -> Optional[str]:
        """Map vendor name to canonical ID"""
        if not vendor_name:
            return None
        
        vendor_lower = vendor_name.lower().strip()
        
        for key, vendor_id in self.VENDOR_DATABASE.items():
            if key in vendor_lower or vendor_lower in key:
                return vendor_id
        
        return None
    
    def classify_invoice(self, text: str, metadata: Dict[str, Any] = None) -> Dict:
        """
        Main classification method - extracts all structured data
        
        Args:
            text: OCR extracted text from invoice
            metadata: Additional metadata (pdf_path, task_id, etc.)
            
        Returns:
            Dictionary with structured invoice data
        """
        logger.info("Classifying invoice text")
        
        # Initialize invoice data
        invoice = InvoiceData()
        
        # Extract all fields
        invoice.invoice_id = self.extract_invoice_id(text)
        invoice.order_id = self.extract_order_id(text)
        invoice.customer_name = self.extract_customer_name(text)
        invoice.extracted_vendor_name = self.extract_vendor_name(text)
        invoice.canonical_vendor_id = self.get_canonical_vendor_id(invoice.extracted_vendor_name)
        
        # Shipping info
        shipping_info = self.extract_shipping_info(text)
        invoice.ship_mode = shipping_info['ship_mode']
        invoice.ship_to_address = shipping_info['ship_address']
        
        # Date
        invoice.date = self.extract_date(text)
        
        # Currency
        extracted_currency, currency_code = self.extract_currency(text)
        invoice.extracted_currency = extracted_currency
        invoice.currency = currency_code
        
        # Amounts
        amounts = self.extract_amounts(text)
        invoice.sub_total = amounts['sub_total']
        invoice.discount = amounts['discount']
        invoice.shipping_fee = amounts['shipping_fee']
        invoice.total_amount_payable = amounts['total_amount_payable']
        
        # Line items
        invoice.line_items = self.extract_line_items(text)
        
        # Generate description
        if invoice.invoice_id and invoice.extracted_vendor_name and invoice.total_amount_payable:
            invoice.description = f"Invoice {invoice.invoice_id} from {invoice.extracted_vendor_name} for {invoice.total_amount_payable} {invoice.extracted_currency or ''}."
        
        # Add metadata if provided
        if metadata:
            invoice.pdf_path = metadata.get('pdf_path')
            invoice.task_id = metadata.get('task_id')
            invoice.file_link = metadata.get('file_link')
            invoice.auth_email = metadata.get('auth_email')
        
        # Determine if human verification is needed
        confidence_checks = [
            invoice.invoice_id is not None,
            invoice.total_amount_payable is not None,
            invoice.extracted_vendor_name is not None,
            len(invoice.line_items) > 0,
        ]
        
        confidence_score = sum(confidence_checks) / len(confidence_checks)
        
        if confidence_score < 0.5:
            invoice.human_verification_required = True
            invoice.human_verification_reason = "Low confidence in extracted data"
            invoice.status = "pending_verification"
        else:
            invoice.status = "completed"
        
        # Convert to dict
        result = asdict(invoice)
        
        # Convert line items to dict
        result['line_items'] = [asdict(item) for item in invoice.line_items]
        
        logger.info(f"Classification complete. Status: {invoice.status}")
        
        return result


if __name__ == "__main__":
    # Example usage
    classifier = InvoiceClassifier()
    
    sample_text = """
    Add Company Name
    
    Invoice: PPP/0001/25-26
    Date: 2025-10-22
    
    Bill To: Customer ABC
    Ship Via: Sanjay Transportation
    
    Item Description I    1    100000.00
    
    Subtotal: 100000.00
    Discount: 1200.00
    Total: 116800.00 ₹
    """
    
    result = classifier.classify_invoice(sample_text)
    print(json.dumps(result, indent=2))
