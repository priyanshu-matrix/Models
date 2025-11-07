#!/bin/bash

# Invoice OCR & Classification System - Setup Script
# This script sets up the entire environment

set -e  # Exit on error

echo "=========================================="
echo "Invoice OCR & Classification Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check for poppler (required for pdf2image)
echo ""
echo "Checking for poppler-utils..."
if command -v pdfinfo &> /dev/null; then
    echo -e "${GREEN}✓ poppler-utils found${NC}"
else
    echo -e "${YELLOW}⚠ poppler-utils not found${NC}"
    echo ""
    echo "Installing poppler-utils..."
    
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install poppler
        else
            echo -e "${RED}Error: Homebrew not found. Please install Homebrew first:${NC}"
            echo "/bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            exit 1
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        sudo apt-get update
        sudo apt-get install -y poppler-utils
    else
        echo -e "${RED}Error: Unsupported OS. Please install poppler-utils manually.${NC}"
        exit 1
    fi
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing Python dependencies..."
echo "This may take a few minutes (downloading OCR models)..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p uploads
mkdir -p processed
mkdir -p logs
echo -e "${GREEN}✓ Directories created${NC}"

# Download EasyOCR models (optional, will be downloaded on first use)
echo ""
echo "Pre-downloading OCR models (optional)..."
python3 << END
try:
    import easyocr
    reader = easyocr.Reader(['en'], gpu=False)
    print("✓ OCR models downloaded successfully")
except Exception as e:
    print(f"Note: Models will be downloaded on first use: {e}")
END

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file..."
    cat > .env << 'EOF'
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Directories
UPLOAD_DIR=uploads
PROCESSED_DIR=processed

# Logging
LOG_LEVEL=INFO

# OCR Configuration
OCR_LANGUAGES=en
OCR_GPU=False

# API Security (set in production)
# API_KEY=your-secret-key-here
EOF
    echo -e "${GREEN}✓ .env file created${NC}"
fi

# Run tests
echo ""
echo "Running tests..."
python3 test_api.py

echo ""
echo "=========================================="
echo -e "${GREEN}✓ Setup complete!${NC}"
echo "=========================================="
echo ""
echo "To start the API server:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Start server: python3 api.py"
echo ""
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Example usage:"
echo "  curl -X POST http://localhost:8000/api/v1/process-invoice \\"
echo "    -F \"file=@invoice.pdf\" \\"
echo "    -F \"auth_email=user@example.com\""
echo ""
