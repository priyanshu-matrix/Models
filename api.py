"""
FastAPI REST API for Invoice OCR and Classification
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import uuid
import os
from pathlib import Path
import shutil
import logging
from datetime import datetime

# Import our models
import sys
sys.path.insert(0, str(Path(__file__).parent))

from OCR_Model.ocr_engine import InvoiceOCR
from Classification_Model.invoice_classifier import InvoiceClassifier

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Invoice OCR & Classification API",
    description="API for extracting and classifying invoice data",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models (lazy loading for efficiency)
ocr_engine = None
classifier = None

# Directories
UPLOAD_DIR = Path("uploads")
PROCESSED_DIR = Path("processed")
UPLOAD_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)

# In-memory task storage (use Redis/DB in production)
task_storage = {}


# Pydantic models for API
class InvoiceProcessRequest(BaseModel):
    """Request model for invoice processing"""
    auth_email: EmailStr
    order_id: Optional[str] = None


class TaskStatus(BaseModel):
    """Task status response"""
    task_id: str
    status: str
    message: str


class InvoiceResponse(BaseModel):
    """Response model for processed invoice"""
    data: dict


def get_ocr_engine():
    """Lazy load OCR engine"""
    global ocr_engine
    if ocr_engine is None:
        logger.info("Initializing OCR engine...")
        ocr_engine = InvoiceOCR(languages=['en'], gpu=False)
    return ocr_engine


def get_classifier():
    """Lazy load classifier"""
    global classifier
    if classifier is None:
        logger.info("Initializing classifier...")
        classifier = InvoiceClassifier()
    return classifier


def process_invoice_task(task_id: str, file_path: str, auth_email: str, order_id: Optional[str]):
    """Background task for processing invoice"""
    try:
        logger.info(f"Processing task {task_id}")
        
        # Update status
        task_storage[task_id]['status'] = 'processing'
        
        # Get models
        ocr = get_ocr_engine()
        clf = get_classifier()
        
        # Step 1: OCR
        logger.info(f"Running OCR on {file_path}")
        ocr_result = ocr.extract_text(file_path)
        full_text = ocr_result.get('full_text', '')
        
        # Step 2: Classification
        logger.info("Classifying invoice data")
        
        # Prepare metadata
        metadata = {
            'pdf_path': file_path,
            'task_id': task_id,
            'file_link': f"http://localhost:8000/files/{Path(file_path).name}",
            'auth_email': auth_email,
        }
        
        invoice_data = clf.classify_invoice(full_text, metadata)
        
        # Override order_id if provided
        if order_id:
            invoice_data['order_id'] = order_id
        
        # Store result
        task_storage[task_id]['status'] = invoice_data['status']
        task_storage[task_id]['result'] = invoice_data
        task_storage[task_id]['message'] = 'Processing completed successfully'
        
        logger.info(f"Task {task_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Error processing task {task_id}: {str(e)}")
        task_storage[task_id]['status'] = 'failed'
        task_storage[task_id]['message'] = str(e)


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("Starting Invoice Processing API")
    # Pre-load models for faster first request
    get_ocr_engine()
    get_classifier()
    logger.info("API ready to accept requests")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Invoice OCR & Classification API",
        "version": "1.0.0",
        "endpoints": {
            "process": "/api/v1/process-invoice",
            "status": "/api/v1/task/{task_id}",
            "result": "/api/v1/invoice/{task_id}",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "models_loaded": {
            "ocr": ocr_engine is not None,
            "classifier": classifier is not None
        }
    }


@app.post("/api/v1/process-invoice", response_model=TaskStatus)
async def process_invoice(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    auth_email: str = "guest@example.com",
    order_id: Optional[str] = None
):
    """
    Process an invoice file (PDF or image)
    
    Args:
        file: Invoice file (PDF, JPG, PNG, etc.)
        auth_email: User email for authentication
        order_id: Optional order ID
        
    Returns:
        Task status with task_id for tracking
    """
    # Validate file type
    allowed_extensions = {'.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.bmp'}
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Generate task ID
    task_id = str(uuid.uuid4())
    
    # Save uploaded file
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{file_ext}"
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Initialize task
    task_storage[task_id] = {
        'task_id': task_id,
        'status': 'queued',
        'message': 'Task queued for processing',
        'created_at': datetime.utcnow().isoformat(),
        'file_path': str(file_path)
    }
    
    # Add background task
    background_tasks.add_task(
        process_invoice_task,
        task_id,
        str(file_path),
        auth_email,
        order_id
    )
    
    logger.info(f"Created task {task_id} for file {file.filename}")
    
    return TaskStatus(
        task_id=task_id,
        status="queued",
        message="Invoice processing started"
    )


@app.get("/api/v1/task/{task_id}", response_model=TaskStatus)
async def get_task_status(task_id: str):
    """
    Get the status of a processing task
    
    Args:
        task_id: Task ID returned from process-invoice endpoint
        
    Returns:
        Current status of the task
    """
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = task_storage[task_id]
    
    return TaskStatus(
        task_id=task_id,
        status=task['status'],
        message=task['message']
    )


@app.get("/api/v1/invoice/{task_id}", response_model=InvoiceResponse)
async def get_invoice_result(task_id: str):
    """
    Get the processed invoice data
    
    Args:
        task_id: Task ID
        
    Returns:
        Structured invoice data
    """
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = task_storage[task_id]
    
    if task['status'] == 'queued' or task['status'] == 'processing':
        raise HTTPException(status_code=202, detail="Task still processing")
    
    if task['status'] == 'failed':
        raise HTTPException(status_code=500, detail=task['message'])
    
    if 'result' not in task:
        raise HTTPException(status_code=404, detail="Result not found")
    
    return InvoiceResponse(data=task['result'])


@app.get("/files/{file_name}")
async def get_file(file_name: str):
    """
    Serve uploaded files
    
    Args:
        file_name: Name of the file
        
    Returns:
        File
    """
    file_path = UPLOAD_DIR / file_name
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path)


@app.delete("/api/v1/task/{task_id}")
async def delete_task(task_id: str):
    """
    Delete a task and associated files
    
    Args:
        task_id: Task ID
        
    Returns:
        Success message
    """
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = task_storage[task_id]
    
    # Delete file
    file_path = Path(task['file_path'])
    if file_path.exists():
        file_path.unlink()
    
    # Delete task
    del task_storage[task_id]
    
    return {"message": "Task deleted successfully"}


@app.post("/api/v1/process-invoice-sync")
async def process_invoice_sync(
    file: UploadFile = File(...),
    auth_email: str = "guest@example.com",
    order_id: Optional[str] = None
):
    """
    Synchronously process an invoice (blocks until complete)
    
    Args:
        file: Invoice file
        auth_email: User email
        order_id: Optional order ID
        
    Returns:
        Processed invoice data
    """
    # Validate file type
    allowed_extensions = {'.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.bmp'}
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Save file
    file_id = str(uuid.uuid4())
    task_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{file_ext}"
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    try:
        # Get models
        ocr = get_ocr_engine()
        clf = get_classifier()
        
        # OCR
        ocr_result = ocr.extract_text(str(file_path))
        full_text = ocr_result.get('full_text', '')
        
        # Classification
        metadata = {
            'pdf_path': str(file_path),
            'task_id': task_id,
            'file_link': f"http://localhost:8000/files/{file_path.name}",
            'auth_email': auth_email,
        }
        
        invoice_data = clf.classify_invoice(full_text, metadata)
        
        if order_id:
            invoice_data['order_id'] = order_id
        
        return InvoiceResponse(data=invoice_data)
        
    except Exception as e:
        # Clean up file on error
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
