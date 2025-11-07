"""
Quick start script - Run this to start the server quickly
"""

import subprocess
import sys
import os
from pathlib import Path


def check_dependencies():
    """Check if dependencies are installed"""
    try:
        import fastapi
        import easyocr
        import cv2
        import pdf2image
        print("✓ All dependencies installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependencies: {e}")
        print("\nPlease install dependencies first:")
        print("  pip install -r requirements.txt")
        return False


def check_poppler():
    """Check if poppler is installed"""
    try:
        result = subprocess.run(['pdfinfo', '-v'], capture_output=True)
        if result.returncode == 0:
            print("✓ poppler-utils installed")
            return True
    except FileNotFoundError:
        pass
    
    print("✗ poppler-utils not found")
    print("\nPlease install poppler-utils:")
    print("  macOS:   brew install poppler")
    print("  Ubuntu:  sudo apt-get install poppler-utils")
    return False


def create_directories():
    """Create necessary directories"""
    dirs = ['uploads', 'processed', 'logs']
    for d in dirs:
        Path(d).mkdir(exist_ok=True)
    print("✓ Directories created")


def main():
    print("=" * 60)
    print("Invoice OCR & Classification API - Quick Start")
    print("=" * 60)
    print()
    
    # Check environment
    print("Checking environment...")
    
    if not check_poppler():
        sys.exit(1)
    
    if not check_dependencies():
        print("\nInstalling dependencies...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    
    create_directories()
    
    print()
    print("=" * 60)
    print("Starting API server...")
    print("=" * 60)
    print()
    print("API will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print()
    print("Press Ctrl+C to stop the server")
    print()
    
    # Start server
    try:
        import uvicorn
        uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
    except Exception as e:
        print(f"\nError starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
