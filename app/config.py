import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb+srv://devServerAccess:DH5ZEd8rAAHolvxA@rootdatabase.yojxkcd.mongodb.net/globemitra")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-gemini-api-key")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# CORS origins from environment or defaults
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", 
    '["http://localhost:3000","http://localhost:4173","http://localhost:4174","http://localhost:4175","http://localhost:8080","http://localhost:8081","http://127.0.0.1:3000","http://127.0.0.1:4173","http://127.0.0.1:4174","http://127.0.0.1:4175","http://127.0.0.1:8080","http://127.0.0.1:8081"]')

try:
    allowed_origins = json.loads(ALLOWED_ORIGINS)
except json.JSONDecodeError:
    allowed_origins = ["http://localhost:3000", "http://localhost:4173", "http://localhost:4174", "http://localhost:4175", "http://localhost:8080", "http://127.0.0.1:3000", "http://127.0.0.1:4173", "http://127.0.0.1:4174", "http://127.0.0.1:4175", "http://127.0.0.1:8080"]

# Configuration loaded successfully
