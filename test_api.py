"""
Test script for Invoice OCR & Classification API
"""

import requests
import time
import json


def test_health_check():
    """Test health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get("http://localhost:8000/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_sync_processing(file_path: str):
    """Test synchronous invoice processing"""
    print("\n=== Testing Synchronous Processing ===")
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {
            'auth_email': 'test@example.com',
            'order_id': 'order123'
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/process-invoice-sync",
            files=files,
            data=data
        )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        return True
    else:
        print(f"Error: {response.text}")
        return False


def test_async_processing(file_path: str):
    """Test asynchronous invoice processing"""
    print("\n=== Testing Asynchronous Processing ===")
    
    # Step 1: Upload file
    print("\n1. Uploading file...")
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {
            'auth_email': 'test@example.com',
            'order_id': 'order456'
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/process-invoice",
            files=files,
            data=data
        )
    
    if response.status_code != 200:
        print(f"Upload failed: {response.text}")
        return False
    
    task_data = response.json()
    task_id = task_data['task_id']
    print(f"Task ID: {task_id}")
    print(f"Status: {task_data['status']}")
    
    # Step 2: Poll for status
    print("\n2. Polling for status...")
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        time.sleep(2)  # Wait 2 seconds between polls
        attempt += 1
        
        status_response = requests.get(
            f"http://localhost:8000/api/v1/task/{task_id}"
        )
        
        status_data = status_response.json()
        print(f"Attempt {attempt}: {status_data['status']}")
        
        if status_data['status'] in ['completed', 'pending_verification', 'failed']:
            break
    
    # Step 3: Get result
    print("\n3. Fetching result...")
    result_response = requests.get(
        f"http://localhost:8000/api/v1/invoice/{task_id}"
    )
    
    if result_response.status_code == 200:
        result = result_response.json()
        print(f"Invoice Data: {json.dumps(result, indent=2)}")
        return True
    else:
        print(f"Failed to get result: {result_response.text}")
        return False


def test_with_sample_text():
    """Test with sample invoice text directly"""
    print("\n=== Testing with Sample Invoice Text ===")
    
    from Classification_Model.invoice_classifier import InvoiceClassifier
    
    sample_invoice = """
    Add Company Name
    123 Business Street
    City, State 12345
    
    INVOICE
    
    Invoice Number: PPP/0001/25-26
    Date: 2025-10-22
    Order ID: order101
    
    Bill To:
    ABC Corporation
    456 Customer Ave
    
    Ship Via: Sanjay Transportation
    
    ITEMS:
    Item Description I                1       100,000.00
    
    Subtotal:                                100,000.00
    Discount:                                  1,200.00
    Shipping:                                      0.00
    
    TOTAL AMOUNT: ₹116,800.00
    
    Payment Terms: Net 30
    """
    
    classifier = InvoiceClassifier()
    result = classifier.classify_invoice(sample_invoice)
    
    print(f"Classification Result: {json.dumps(result, indent=2)}")
    
    # Validate key fields
    assert result['invoice_id'] == 'PPP/0001/25-26', "Invoice ID mismatch"
    assert result['total_amount_payable'] == 116800.0, "Total amount mismatch"
    assert result['currency'] == 'INR', "Currency mismatch"
    
    print("\n✅ All validation checks passed!")
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("Invoice OCR & Classification API Test Suite")
    print("=" * 60)
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ Health check failed! Is the server running?")
        print("Start the server with: python api.py")
        return
    
    print("\n✅ Health check passed!")
    
    # Test 2: Sample text (no server needed)
    if not test_with_sample_text():
        print("\n❌ Sample text test failed!")
        return
    
    # Test 3 & 4: File processing (requires actual file)
    print("\n" + "=" * 60)
    print("File Processing Tests")
    print("=" * 60)
    print("\nTo test file processing, provide a path to an invoice file:")
    print("Example: test_file = 'path/to/invoice.pdf'")
    print("\nSkipping file tests (no test file provided)")
    
    # Uncomment and provide a test file to run these tests:
    # test_file = "path/to/your/test/invoice.pdf"
    # if os.path.exists(test_file):
    #     test_sync_processing(test_file)
    #     test_async_processing(test_file)
    # else:
    #     print(f"\nTest file not found: {test_file}")
    
    print("\n" + "=" * 60)
    print("Test Suite Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
