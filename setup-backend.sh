#!/bin/bash

# TripPilot Backend Setup Script
# This script sets up the backend to run independently

set -e  # Exit on any error

echo "🚀 Setting up TripPilot Backend..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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



# Check Python version
print_status "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
MIN_VERSION="3.8"

if [ "$(printf '%s\n' "$MIN_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$MIN_VERSION" ]; then
    print_error "Python 3.8+ is required. Found: $PYTHON_VERSION"
    exit 1
fi

print_success "Python $PYTHON_VERSION is compatible"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip
pip install numpy==1.24.3 torch==2.1.0

# Install dependencies
print_status "Installing Python dependencies..."
pip install -r backend/requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_status "Creating .env file..."
    cat > .env << EOF
# MongoDB Configuration
MONGODB_URL=mongodb+srv://devServerAccess:DH5ZEd8rAAHolvxA@rootdatabase.yojxkcd.mongodb.net/trippilot

# Google Gemini AI Configuration  
GEMINI_API_KEY=your-gemini-api-key

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true

# CORS Configuration
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:5173","http://127.0.0.1:3000","http://127.0.0.1:5173"]
EOF
    print_warning "Please update the GEMINI_API_KEY in .env file"
else
    print_warning ".env file already exists"
fi

# Database already populated in production MongoDB Atlas
print_status "Database connection will be tested on server start..."

# Test the setup
print_status "Testing server startup..."
timeout 10 uvicorn app.main:app --host 0.0.0.0 --port 8000 &
SERVER_PID=$!
sleep 5

# Check if server is responding
if curl -s http://localhost:8000/health > /dev/null; then
    print_success "Backend server is working correctly"
    kill $SERVER_PID 2>/dev/null
else
    print_error "Backend server failed to start properly"
    kill $SERVER_PID 2>/dev/null
    exit 1
fi

print_success "Backend setup completed successfully!"
echo ""
echo "📋 Next Steps:"
echo "1. Update the GEMINI_API_KEY in .env file"
echo "2. Run 'source venv/bin/activate' to activate the virtual environment"
echo "3. Run 'uvicorn app.main:app --host 0.0.0.0 --port 8000' to start the server"
echo "4. Or use 'chmod +x start.sh && ./start.sh' for production start"
echo ""
echo "🌐 Server will be available at: http://localhost:8000"
echo "📖 API Documentation: http://localhost:8000/docs"
