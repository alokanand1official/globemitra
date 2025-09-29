#!/bin/bash

# GlobeMitra Backend Start Script
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

echo "🚀 Starting GlobeMitra Backend..."

# Check if we're in the backend directory
if [ ! -f "app/main.py" ]; then
    print_error "Please run this script from the backend directory"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Load environment variables if .env exists
if [ -f ".env" ]; then
    print_status "Loading environment variables..."
    export $(cat .env | grep -v '^#' | xargs)
else
    print_warning ".env file not found. Using default configuration."
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Check if uvicorn is installed in the virtual environment
if ! ./venv/bin/python -c "import uvicorn" &> /dev/null; then
    print_warning "uvicorn not found. Installing dependencies..."
    ./venv/bin/pip install -r requirements-minimal.txt
fi

# Check if GEMINI_API_KEY is set
if [ "$GEMINI_API_KEY" = "your-gemini-api-key" ] || [ -z "$GEMINI_API_KEY" ]; then
    print_warning "GEMINI_API_KEY not configured. Some features may not work."
fi

# Set default values
HOST=${HOST:-"0.0.0.0"}
PORT=${PORT:-8000}

print_success "Starting GlobeMitra Backend Server..."
print_status "Server will be available at: http://${HOST}:${PORT}"
print_status "API Documentation: http://${HOST}:${PORT}/docs"
print_status "Press Ctrl+C to stop the server"
echo ""

# Start the server
./venv/bin/uvicorn app.main:app --host ${HOST} --port ${PORT} --reload