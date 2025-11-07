# Invoice OCR & Classification System - Quick Reference

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```bash
cd "/Users/priyanshupandey/Desktop/Models"
./setup.sh
```

### Option 2: Manual Setup
```bash
# Install poppler
brew install poppler  # macOS

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start server
python3 start.py
```

### Option 3: Quick Start
```bash
python3 start.py  # Auto-installs dependencies and starts server
```

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint with API info |
| `/health` | GET | Health check |
| `/docs` | GET | Interactive API documentation |
| `/api/v1/process-invoice` | POST | Process invoice (async) |
| `/api/v1/process-invoice-sync` | POST | Process invoice (sync) |
| `/api/v1/task/{task_id}` | GET | Get task status |
| `/api/v1/invoice/{task_id}` | GET | Get invoice result |
| `/files/{filename}` | GET | Download uploaded file |

## 💡 Usage Examples

### cURL - Async Processing
```bash
# Upload invoice
curl -X POST "http://localhost:8000/api/v1/process-invoice" \
  -F "file=@invoice.pdf" \
  -F "auth_email=user@example.com" \
  -F "order_id=order101"

# Check status
curl "http://localhost:8000/api/v1/task/{task_id}"

# Get result
curl "http://localhost:8000/api/v1/invoice/{task_id}"
```

### cURL - Sync Processing
```bash
curl -X POST "http://localhost:8000/api/v1/process-invoice-sync" \
  -F "file=@invoice.pdf" \
  -F "auth_email=user@example.com" | jq
```

### Python
```python
import requests

# Sync processing
with open('invoice.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/process-invoice-sync',
        files={'file': f},
        data={'auth_email': 'user@example.com'}
    )

result = response.json()['data']
print(f"Invoice: {result['invoice_id']}")
print(f"Total: {result['total_amount_payable']} {result['currency']}")
```

### JavaScript
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('auth_email', 'user@example.com');

fetch('http://localhost:8000/api/v1/process-invoice-sync', {
  method: 'POST',
  body: formData
})
.then(res => res.json())
.then(data => console.log(data));
```

## 📊 Response Format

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
    "description": "Invoice PPP/0001/25-26...",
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
    "pdf_path": "uploads/xxx.pdf",
    "task_id": "xxx",
    "file_link": "http://localhost:8000/files/xxx.pdf",
    "auth_email": "user@example.com"
  }
}
```

## 🔧 Configuration

### Add Custom Vendors
Edit `Classification_Model/invoice_classifier.py`:

```python
VENDOR_DATABASE = {
    'add company name': 'VEND_0006',
    'your vendor': 'VEND_0007',  # Add here
}
```

### Adjust OCR Settings
Edit `OCR_Model/ocr_engine.py`:

```python
# GPU acceleration
ocr = InvoiceOCR(languages=['en'], gpu=True)

# Multiple languages
ocr = InvoiceOCR(languages=['en', 'hi', 'es'], gpu=False)

# Higher quality PDF
ocr.extract_text_from_pdf(pdf_path, dpi=300)
```

## 📁 Project Structure

```
Models/
├── OCR_Model/
│   ├── __init__.py
│   └── ocr_engine.py          # OCR text extraction
├── Classification_Model/
│   ├── __init__.py
│   └── invoice_classifier.py  # Data classification
├── api.py                      # FastAPI server
├── start.py                    # Quick start script
├── setup.sh                    # Setup script
├── test_api.py                 # Test suite
├── example_client.py           # Usage examples
├── requirements.txt            # Dependencies
├── openapi.json                # API specification
├── README.md                   # Full documentation
└── QUICKSTART.md              # This file
```

## 🧪 Testing

```bash
# Run tests
python3 test_api.py

# Test with your own invoice
python3 -c "
from OCR_Model.ocr_engine import InvoiceOCR
from Classification_Model.invoice_classifier import InvoiceClassifier

ocr = InvoiceOCR()
clf = InvoiceClassifier()

text = ocr.extract_text('invoice.pdf')['full_text']
result = clf.classify_invoice(text)
print(result)
"
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `poppler not found` | Install: `brew install poppler` (macOS) |
| Low OCR accuracy | Increase DPI, enable preprocessing |
| Missing fields | Add custom regex patterns in classifier |
| Import errors | Run `pip install -r requirements.txt` |

## 📚 Documentation

- **Full Documentation**: See `README.md`
- **API Docs**: http://localhost:8000/docs (when server running)
- **OpenAPI Spec**: See `openapi.json`
- **Examples**: See `example_client.py`

## 🎯 Performance Tips

1. **Use GPU** (if available): `gpu=True` in OCR init
2. **Reduce DPI** for speed: `dpi=150` instead of 200
3. **Production server**: Use `gunicorn` instead of `uvicorn`
4. **Batch processing**: Use async endpoint for multiple files

## 📦 Deployment

### Docker
```bash
docker build -t invoice-api .
docker run -p 8000:8000 invoice-api
```

### Production
```bash
gunicorn api:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📞 Support

For issues or questions:
1. Check `README.md` for detailed documentation
2. Review `example_client.py` for usage examples
3. Test with `test_api.py`
4. Check `/health` endpoint for system status

---

**Ready to process invoices!** 🎉

Start server: `python3 start.py`
