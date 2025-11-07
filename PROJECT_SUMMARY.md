# 📋 Invoice OCR & Classification System - Complete Guide

## 🎯 System Overview

This is a **production-ready, lightweight invoice processing system** that:

1. **Extracts text** from invoice PDFs and images using OCR (EasyOCR)
2. **Classifies and structures** the data using intelligent pattern matching
3. **Exposes a REST API** for easy integration

### ✨ Key Features

- ✅ Lightweight OCR engine (EasyOCR)
- ✅ Multi-format support (PDF, JPG, PNG, TIFF, BMP)
- ✅ Structured JSON output matching your exact schema
- ✅ FastAPI REST API with async support
- ✅ Background task processing
- ✅ Human verification flagging
- ✅ Docker support
- ✅ Comprehensive documentation

---

## 🚀 Getting Started (3 Steps)

### Step 1: Install System Dependencies

**macOS:**
```bash
brew install poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get install poppler-utils
```

### Step 2: Install Python Dependencies

```bash
cd "/Users/priyanshupandey/Desktop/Models"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Start the Server

```bash
python3 start.py
```

That's it! Server runs at: **http://localhost:8000**

---

## 📡 API Usage

### Example 1: Process Invoice (Synchronous)

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/process-invoice-sync" \
  -F "file=@invoice.pdf" \
  -F "auth_email=techzorg48@gmail.com" \
  -F "order_id=order101"
```

**Response:**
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
        "quantity": 1.0,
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
    "auth_email": "techzorg48@gmail.com"
  }
}
```

### Example 2: Process Invoice (Asynchronous)

**Step 1 - Upload:**
```bash
curl -X POST "http://localhost:8000/api/v1/process-invoice" \
  -F "file=@invoice.pdf" \
  -F "auth_email=user@example.com"
```

**Response:**
```json
{
  "task_id": "b476337a-b9b8-46ff-bbf5-c6b353ce81af",
  "status": "queued",
  "message": "Invoice processing started"
}
```

**Step 2 - Check Status:**
```bash
curl "http://localhost:8000/api/v1/task/b476337a-b9b8-46ff-bbf5-c6b353ce81af"
```

**Step 3 - Get Result:**
```bash
curl "http://localhost:8000/api/v1/invoice/b476337a-b9b8-46ff-bbf5-c6b353ce81af"
```

---

## 🐍 Python Client Example

```python
import requests

# Upload invoice
with open('invoice.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/process-invoice-sync',
        files={'file': f},
        data={
            'auth_email': 'user@example.com',
            'order_id': 'order101'
        }
    )

# Get result
invoice_data = response.json()['data']

# Access extracted data
print(f"Invoice ID: {invoice_data['invoice_id']}")
print(f"Vendor: {invoice_data['extracted_vendor_name']}")
print(f"Total: {invoice_data['total_amount_payable']} {invoice_data['currency']}")
print(f"Line Items: {len(invoice_data['line_items'])}")
```

For more examples, see `example_client.py`

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Invoice File   │
│  (PDF/Image)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   OCR Engine    │  ← EasyOCR (lightweight)
│  Extract Text   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Classifier    │  ← Pattern matching + rules
│  Structure Data │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  JSON Response  │  ← Your exact schema
└─────────────────┘
```

### Components

1. **OCR Model** (`OCR_Model/ocr_engine.py`)
   - Text extraction from PDFs and images
   - Image preprocessing for better accuracy
   - EasyOCR engine (GPU optional)

2. **Classification Model** (`Classification_Model/invoice_classifier.py`)
   - Rule-based data extraction
   - Pattern matching with regex
   - Vendor database mapping
   - Currency detection
   - Line item parsing

3. **API** (`api.py`)
   - FastAPI REST endpoints
   - Async background processing
   - File upload handling
   - Task tracking

---

## 📁 Project Structure

```
Models/
├── OCR_Model/
│   ├── __init__.py
│   └── ocr_engine.py              # OCR text extraction
│
├── Classification_Model/
│   ├── __init__.py
│   └── invoice_classifier.py      # Data classification
│
├── api.py                          # FastAPI server
├── start.py                        # Quick start script
├── setup.sh                        # Automated setup
├── test_api.py                     # Test suite
├── example_client.py               # Usage examples
│
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Docker container
├── docker-compose.yml              # Docker Compose config
│
├── README.md                       # Full documentation
├── QUICKSTART.md                   # Quick reference
└── PROJECT_SUMMARY.md             # This file
```

---

## 🔧 Customization

### Add Custom Vendors

Edit `Classification_Model/invoice_classifier.py`:

```python
VENDOR_DATABASE = {
    'add company name': 'VEND_0006',
    'acme corp': 'VEND_0001',
    'your company': 'VEND_0007',  # Add your vendors here
}
```

### Adjust OCR Settings

```python
from OCR_Model.ocr_engine import InvoiceOCR

# Enable GPU acceleration
ocr = InvoiceOCR(languages=['en'], gpu=True)

# Support multiple languages
ocr = InvoiceOCR(languages=['en', 'hi', 'es'], gpu=False)

# Increase quality
ocr.extract_text_from_pdf(pdf_path, dpi=300)  # Default: 200
```

### Add Custom Extraction Patterns

Edit `Classification_Model/invoice_classifier.py` and add your regex patterns:

```python
def extract_custom_field(self, text: str):
    patterns = [
        r'Your Pattern Here: (.+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None
```

---

## 🐳 Docker Deployment

### Build and Run

```bash
# Build image
docker build -t invoice-api .

# Run container
docker run -p 8000:8000 invoice-api
```

### Using Docker Compose

```bash
docker-compose up -d
```

---

## 🧪 Testing

### Run Test Suite

```bash
python3 test_api.py
```

### Test Individual Components

```python
# Test OCR
from OCR_Model.ocr_engine import InvoiceOCR
ocr = InvoiceOCR()
result = ocr.extract_text('invoice.pdf')
print(result['full_text'])

# Test Classifier
from Classification_Model.invoice_classifier import InvoiceClassifier
clf = InvoiceClassifier()
data = clf.classify_invoice(result['full_text'])
print(data)
```

---

## 📊 Supported Fields

The system extracts the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `invoice_id` | string | Invoice number/ID |
| `order_id` | string | Purchase order ID |
| `customer_name` | string | Customer/bill-to name |
| `extracted_vendor_name` | string | Vendor/company name |
| `canonical_vendor_id` | string | Mapped vendor ID |
| `ship_to_address` | string | Shipping address |
| `date` | string | Invoice date (YYYY-MM-DD) |
| `ship_mode` | string | Shipping method |
| `description` | string | Auto-generated description |
| `line_items` | array | Product items with qty and price |
| `extracted_currency` | string | Currency symbol |
| `currency` | string | ISO currency code |
| `sub_total` | number | Subtotal amount |
| `discount` | number | Discount amount |
| `shipping_fee` | number | Shipping charges |
| `total_amount_payable` | number | Total amount |
| `human_verification_required` | boolean | Needs review? |
| `status` | string | Processing status |

---

## 🎯 Performance

### Benchmarks (approximate)

- **Single page invoice**: 2-5 seconds
- **Multi-page PDF**: 3-10 seconds
- **High-resolution image**: 5-8 seconds

### Optimization Tips

1. **Use GPU** (if available): `gpu=True`
2. **Lower DPI** for speed: `dpi=150`
3. **Batch processing**: Use async endpoint
4. **Production server**: Use gunicorn with multiple workers

```bash
gunicorn api:app -w 4 -k uvicorn.workers.UvicornWorker
```

---

## 🔒 Security Considerations

### For Production

1. **Add API authentication**
2. **Rate limiting**
3. **Input validation**
4. **File size limits**
5. **Secure file storage**
6. **HTTPS only**

Example with API key:

```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-key"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| **poppler not found** | Install: `brew install poppler` (macOS)<br>`sudo apt-get install poppler-utils` (Ubuntu) |
| **Low OCR accuracy** | • Increase DPI: `dpi=300`<br>• Enable preprocessing<br>• Check image quality |
| **Missing fields** | • Add custom patterns in classifier<br>• Check invoice format<br>• Enable debug logging |
| **Import errors** | • Activate venv: `source venv/bin/activate`<br>• Install deps: `pip install -r requirements.txt` |
| **Out of memory** | • Reduce DPI<br>• Process pages individually<br>• Use smaller images |

---

## 📚 API Documentation

### Interactive Docs

When server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### OpenAPI Specification

See `openapi.json` for the complete API specification.

---

## 🔄 Workflow Example

### Complete Processing Workflow

```python
import requests
import time

# 1. Upload invoice
with open('invoice.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/process-invoice',
        files={'file': f},
        data={'auth_email': 'user@example.com'}
    )
task_id = response.json()['task_id']

# 2. Poll for completion
while True:
    status = requests.get(f'http://localhost:8000/api/v1/task/{task_id}').json()
    if status['status'] in ['completed', 'failed']:
        break
    time.sleep(2)

# 3. Get result
result = requests.get(f'http://localhost:8000/api/v1/invoice/{task_id}').json()
invoice = result['data']

# 4. Use the data
print(f"Processed invoice {invoice['invoice_id']}")
print(f"Total: {invoice['total_amount_payable']} {invoice['currency']}")
```

---

## 🎓 Learning Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **EasyOCR**: https://github.com/JaidedAI/EasyOCR
- **OpenCV**: https://opencv.org/

---

## 📈 Future Enhancements

Potential improvements:

1. **Machine Learning**: Train custom model for better accuracy
2. **Database**: Add PostgreSQL for persistence
3. **Queue**: Use Celery + Redis for robust task queue
4. **Webhooks**: Notify on completion
5. **Batch processing**: Handle multiple files
6. **Multi-language**: Expand language support
7. **Table extraction**: Better table parsing
8. **Confidence scores**: Per-field confidence
9. **Auto-correction**: Spell check and validation
10. **Dashboard**: Web UI for monitoring

---

## ✅ Checklist

Before deploying to production:

- [ ] Install all dependencies
- [ ] Test with sample invoices
- [ ] Add API authentication
- [ ] Configure CORS properly
- [ ] Set up HTTPS
- [ ] Configure file upload limits
- [ ] Add logging and monitoring
- [ ] Set up database (optional)
- [ ] Configure backup strategy
- [ ] Load test the API
- [ ] Document custom patterns
- [ ] Train team on usage

---

## 🎉 You're All Set!

Your invoice processing system is ready to use!

**Quick Commands:**

```bash
# Start development server
python3 start.py

# Run tests
python3 test_api.py

# View examples
python3 example_client.py

# Docker deployment
docker-compose up -d
```

**Next Steps:**

1. Test with your own invoices
2. Customize vendor database
3. Add custom extraction patterns
4. Integrate with your application
5. Deploy to production

---

**Need Help?**

- Check `README.md` for detailed docs
- See `QUICKSTART.md` for quick reference
- Review `example_client.py` for code examples
- Test with `test_api.py`

**Happy Invoice Processing! 🚀**
