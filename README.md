# Invoice OCR & Classification System

A lightweight, production-ready OCR and classification system for extracting structured data from invoice documents (PDFs and images).

## Features

- **Lightweight OCR**: Uses EasyOCR for accurate text extraction
- **Smart Classification**: Rule-based extraction with pattern matching
- **RESTful API**: FastAPI-based API with async support
- **Multi-format Support**: PDF, JPG, PNG, TIFF, BMP
- **Structured Output**: Returns JSON with all invoice details
- **Background Processing**: Async task processing for large files
- **Human Verification**: Automatic flagging of low-confidence extractions

## System Architecture

```
┌─────────────┐
│   Invoice   │
│  (PDF/IMG)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  OCR Engine │ (EasyOCR)
│   Extract   │
│    Text     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Classifier  │
│   Extract   │
│  Structured │
│    Data     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   JSON      │
│  Response   │
└─────────────┘
```

## Installation

### 1. System Dependencies

**macOS:**
```bash
brew install poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

**Windows:**
Download Poppler from: http://blog.alivate.com.au/poppler-windows/

### 2. Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Fix Import Paths

The folder structure needs underscores for Python imports:
```bash
# Rename folders
mv "OCR Model" "OCR_Model"
mv "Classification Model" "Classification_Model"
```

## Project Structure

```
Models/
├── OCR_Model/
│   └── ocr_engine.py          # OCR text extraction
├── Classification_Model/
│   └── invoice_classifier.py  # Data extraction & classification
├── api.py                      # FastAPI REST API
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── uploads/                    # Uploaded files (auto-created)
└── processed/                  # Processed files (auto-created)
```

## Usage

### Start the API Server

```bash
python api.py
```

Server will start at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### API Endpoints

#### 1. **Process Invoice (Async)**

```bash
curl -X POST "http://localhost:8000/api/v1/process-invoice" \
  -F "file=@invoice.pdf" \
  -F "auth_email=user@example.com" \
  -F "order_id=order101"
```

Response:
```json
{
  "task_id": "b476337a-b9b8-46ff-bbf5-c6b353ce81af",
  "status": "queued",
  "message": "Invoice processing started"
}
```

#### 2. **Check Task Status**

```bash
curl "http://localhost:8000/api/v1/task/b476337a-b9b8-46ff-bbf5-c6b353ce81af"
```

#### 3. **Get Invoice Result**

```bash
curl "http://localhost:8000/api/v1/invoice/b476337a-b9b8-46ff-bbf5-c6b353ce81af"
```

Response:
```json
{
  "data": {
    "invoice_id": "PPP/0001/25-26",
    "order_id": "order101",
    "customer_name": null,
    "extracted_vendor_name": "Add Company Name",
    "canonical_vendor_id": "VEND_0006",
    "ship_to_address": null,
    "date": "2025-10-22",
    "ship_mode": "Sanjay Transportation",
    "description": "Invoice PPP/0001/25-26 from Add Company Name for 116800.00 ₹.",
    "line_items": [
      {
        "product_name": "Item Description I",
        "quantity": 1,
        "unit_cost": 100000.0
      }
    ],
    "extracted_currency": "₹",
    "currency": "INR",
    "sub_total": 100000.0,
    "discount": 1200.0,
    "shipping_fee": 0.0,
    "total_amount_payable": 116800.0,
    "human_verification_required": false,
    "human_verification_reason": null,
    "status": "completed",
    "pdf_path": "uploads/4b09e9bd-ed58-4502-bb8a-a316063425ce.pdf",
    "task_id": "b476337a-b9b8-46ff-bbf5-c6b353ce81af",
    "file_link": "http://localhost:8000/files/4b09e9bd-ed58-4502-bb8a-a316063425ce.pdf",
    "auth_email": "user@example.com"
  }
}
```

#### 4. **Process Invoice (Sync)**

For immediate results without task tracking:

```bash
curl -X POST "http://localhost:8000/api/v1/process-invoice-sync" \
  -F "file=@invoice.pdf" \
  -F "auth_email=user@example.com"
```

### Python Client Example

```python
import requests

# Upload and process invoice
with open('invoice.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/process-invoice',
        files={'file': f},
        data={
            'auth_email': 'user@example.com',
            'order_id': 'order101'
        }
    )

task_id = response.json()['task_id']

# Check status
status_response = requests.get(
    f'http://localhost:8000/api/v1/task/{task_id}'
)
print(status_response.json())

# Get result (when status is 'completed')
result_response = requests.get(
    f'http://localhost:8000/api/v1/invoice/{task_id}'
)
invoice_data = result_response.json()['data']
print(invoice_data)
```

## Supported Data Fields

The system extracts the following fields:

- **Invoice Information**: invoice_id, order_id, date
- **Vendor Information**: extracted_vendor_name, canonical_vendor_id
- **Customer Information**: customer_name, ship_to_address
- **Shipping**: ship_mode
- **Line Items**: product_name, quantity, unit_cost
- **Financial**: sub_total, discount, shipping_fee, total_amount_payable
- **Currency**: extracted_currency, currency (ISO code)
- **Metadata**: pdf_path, task_id, file_link, auth_email
- **Quality Control**: human_verification_required, status

## Customization

### Add Custom Vendors

Edit `Classification_Model/invoice_classifier.py`:

```python
VENDOR_DATABASE = {
    'add company name': 'VEND_0006',
    'your company': 'VEND_0007',  # Add your vendors
    'acme corp': 'VEND_0001',
}
```

### Adjust OCR Settings

Edit `OCR_Model/ocr_engine.py`:

```python
# Enable GPU acceleration
ocr = InvoiceOCR(languages=['en', 'hi'], gpu=True)

# Adjust DPI for PDF conversion
ocr.extract_text_from_pdf(pdf_path, dpi=300)  # Higher DPI = better quality
```

### Add More Languages

```python
# Support multiple languages
ocr = InvoiceOCR(languages=['en', 'es', 'fr', 'de'], gpu=False)
```

## Performance Optimization

### 1. Use GPU (if available)

```python
ocr = InvoiceOCR(languages=['en'], gpu=True)
```

### 2. Reduce DPI for faster processing

```python
ocr.extract_text_from_pdf(pdf_path, dpi=150)  # Default: 200
```

### 3. Use Production Server

```bash
# Instead of uvicorn, use gunicorn
gunicorn api:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Production Deployment

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    poppler-utils \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t invoice-api .
docker run -p 8000:8000 invoice-api
```

### Environment Variables

Create `.env` file:
```
API_HOST=0.0.0.0
API_PORT=8000
UPLOAD_DIR=uploads
PROCESSED_DIR=processed
LOG_LEVEL=INFO
```

## Troubleshooting

### Issue: "poppler not found"
**Solution**: Install poppler-utils (see Installation section)

### Issue: Low OCR accuracy
**Solution**: 
- Increase DPI: `dpi=300`
- Enable preprocessing: `preprocess=True`
- Check image quality

### Issue: Missing fields in output
**Solution**: 
- Check if invoice format matches expected patterns
- Add custom regex patterns in `invoice_classifier.py`
- Enable debug logging

## Testing

```python
# Test OCR
from OCR_Model.ocr_engine import InvoiceOCR

ocr = InvoiceOCR()
result = ocr.extract_text('test_invoice.pdf')
print(result['full_text'])

# Test Classifier
from Classification_Model.invoice_classifier import InvoiceClassifier

clf = InvoiceClassifier()
invoice_data = clf.classify_invoice(result['full_text'])
print(invoice_data)
```

## License

MIT License

## Support

For issues or questions, please create an issue in the repository.
