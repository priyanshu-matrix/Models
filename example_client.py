"""
Example client for Invoice OCR & Classification API
Demonstrates how to use the API from Python
"""

import requests
import time
import json
from pathlib import Path
from typing import Optional


class InvoiceAPIClient:
    """Client for Invoice Processing API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of the API server
        """
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> dict:
        """Check if API is healthy"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def process_invoice_sync(
        self,
        file_path: str,
        auth_email: str,
        order_id: Optional[str] = None
    ) -> dict:
        """
        Process invoice synchronously (waits for completion)
        
        Args:
            file_path: Path to invoice file
            auth_email: User email
            order_id: Optional order ID
            
        Returns:
            Invoice data
        """
        with open(file_path, 'rb') as f:
            files = {'file': f}
            data = {
                'auth_email': auth_email,
            }
            if order_id:
                data['order_id'] = order_id
            
            response = self.session.post(
                f"{self.base_url}/api/v1/process-invoice-sync",
                files=files,
                data=data
            )
            response.raise_for_status()
            return response.json()['data']
    
    def process_invoice_async(
        self,
        file_path: str,
        auth_email: str,
        order_id: Optional[str] = None
    ) -> str:
        """
        Start async invoice processing
        
        Args:
            file_path: Path to invoice file
            auth_email: User email
            order_id: Optional order ID
            
        Returns:
            Task ID
        """
        with open(file_path, 'rb') as f:
            files = {'file': f}
            data = {
                'auth_email': auth_email,
            }
            if order_id:
                data['order_id'] = order_id
            
            response = self.session.post(
                f"{self.base_url}/api/v1/process-invoice",
                files=files,
                data=data
            )
            response.raise_for_status()
            return response.json()['task_id']
    
    def get_task_status(self, task_id: str) -> dict:
        """Get status of processing task"""
        response = self.session.get(f"{self.base_url}/api/v1/task/{task_id}")
        response.raise_for_status()
        return response.json()
    
    def get_invoice_result(self, task_id: str) -> dict:
        """Get invoice processing result"""
        response = self.session.get(f"{self.base_url}/api/v1/invoice/{task_id}")
        response.raise_for_status()
        return response.json()['data']
    
    def wait_for_result(
        self,
        task_id: str,
        max_wait: int = 60,
        poll_interval: int = 2
    ) -> dict:
        """
        Wait for async task to complete and return result
        
        Args:
            task_id: Task ID
            max_wait: Maximum seconds to wait
            poll_interval: Seconds between status checks
            
        Returns:
            Invoice data
        """
        elapsed = 0
        while elapsed < max_wait:
            status = self.get_task_status(task_id)
            
            if status['status'] in ['completed', 'pending_verification']:
                return self.get_invoice_result(task_id)
            elif status['status'] == 'failed':
                raise Exception(f"Task failed: {status['message']}")
            
            time.sleep(poll_interval)
            elapsed += poll_interval
        
        raise TimeoutError(f"Task did not complete within {max_wait} seconds")


def example_sync_processing():
    """Example: Synchronous processing"""
    print("\n" + "=" * 60)
    print("Example 1: Synchronous Processing")
    print("=" * 60 + "\n")
    
    client = InvoiceAPIClient()
    
    # Check health
    health = client.health_check()
    print(f"API Status: {health['status']}")
    
    # Process invoice (replace with your file path)
    invoice_file = "path/to/invoice.pdf"
    
    if not Path(invoice_file).exists():
        print(f"⚠ File not found: {invoice_file}")
        print("Please provide a valid invoice file path")
        return
    
    print(f"\nProcessing: {invoice_file}")
    
    result = client.process_invoice_sync(
        file_path=invoice_file,
        auth_email="user@example.com",
        order_id="order123"
    )
    
    print(f"\n✓ Processing complete!")
    print(f"\nInvoice ID: {result['invoice_id']}")
    print(f"Vendor: {result['extracted_vendor_name']}")
    print(f"Total: {result['total_amount_payable']} {result['extracted_currency']}")
    print(f"Status: {result['status']}")
    
    print(f"\nFull result:")
    print(json.dumps(result, indent=2))


def example_async_processing():
    """Example: Asynchronous processing"""
    print("\n" + "=" * 60)
    print("Example 2: Asynchronous Processing")
    print("=" * 60 + "\n")
    
    client = InvoiceAPIClient()
    
    invoice_file = "path/to/invoice.pdf"
    
    if not Path(invoice_file).exists():
        print(f"⚠ File not found: {invoice_file}")
        print("Please provide a valid invoice file path")
        return
    
    # Start processing
    print(f"Uploading: {invoice_file}")
    task_id = client.process_invoice_async(
        file_path=invoice_file,
        auth_email="user@example.com",
        order_id="order456"
    )
    
    print(f"Task ID: {task_id}")
    print("Waiting for result...")
    
    # Wait for completion
    result = client.wait_for_result(task_id, max_wait=60, poll_interval=2)
    
    print(f"\n✓ Processing complete!")
    print(f"\nInvoice ID: {result['invoice_id']}")
    print(f"Vendor: {result['extracted_vendor_name']}")
    print(f"Total: {result['total_amount_payable']} {result['extracted_currency']}")


def example_batch_processing():
    """Example: Process multiple invoices"""
    print("\n" + "=" * 60)
    print("Example 3: Batch Processing")
    print("=" * 60 + "\n")
    
    client = InvoiceAPIClient()
    
    # List of invoice files
    invoice_files = [
        "invoice1.pdf",
        "invoice2.pdf",
        "invoice3.pdf",
    ]
    
    task_ids = []
    
    # Submit all tasks
    for invoice_file in invoice_files:
        if Path(invoice_file).exists():
            print(f"Submitting: {invoice_file}")
            task_id = client.process_invoice_async(
                file_path=invoice_file,
                auth_email="user@example.com"
            )
            task_ids.append((invoice_file, task_id))
    
    if not task_ids:
        print("⚠ No valid invoice files found")
        return
    
    print(f"\nSubmitted {len(task_ids)} tasks")
    print("Waiting for results...\n")
    
    # Collect results
    results = []
    for filename, task_id in task_ids:
        try:
            result = client.wait_for_result(task_id, max_wait=120)
            results.append({
                'filename': filename,
                'invoice_id': result['invoice_id'],
                'vendor': result['extracted_vendor_name'],
                'total': result['total_amount_payable'],
                'currency': result['extracted_currency'],
                'status': result['status']
            })
            print(f"✓ {filename}: {result['invoice_id']} - {result['total_amount_payable']} {result['extracted_currency']}")
        except Exception as e:
            print(f"✗ {filename}: {str(e)}")
    
    print(f"\n\nProcessed {len(results)} invoices successfully")


def main():
    """Run examples"""
    print("=" * 60)
    print("Invoice API Client Examples")
    print("=" * 60)
    
    print("\nNote: Make sure the API server is running:")
    print("  python api.py")
    print("\nAnd update the file paths in this script with your invoice files")
    
    # Uncomment the example you want to run:
    
    # example_sync_processing()
    # example_async_processing()
    # example_batch_processing()
    
    print("\n\nUncomment the example you want to run in example_client.py")


if __name__ == "__main__":
    main()
