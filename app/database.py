from motor.motor_asyncio import AsyncIOMotorClient
from contextlib import asynccontextmanager
from fastapi import FastAPI
import google.generativeai as genai
from .config import MONGODB_URL, GEMINI_API_KEY

# try:
#     from sentence_transformers import SentenceTransformer
# except ImportError:
#     SentenceTransformer = None


db_client: AsyncIOMotorClient = None
database = None
embedding_model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global db_client, database, embedding_model
    
    # Initialize MongoDB
    db_client = AsyncIOMotorClient(MONGODB_URL)
    database = db_client.globemitra
    
    # Test connection
    try:
        await db_client.admin.command('ping')
        print("✅ Connected to MongoDB successfully!")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")

    # Configure Gemini AI
    if GEMINI_API_KEY != 'your-gemini-api-key':
        genai.configure(api_key=GEMINI_API_KEY)
        print("✅ Gemini AI configured.")
    else:
        print("⚠️ Gemini AI not configured. API key is missing.")
    
    # Initialize embedding model for vector search
    # if SentenceTransformer:
    #     try:
    #         print("🤖 Loading sentence transformer model...")
    #         embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    #         print("✅ Sentence transformer model loaded.")
    #     except Exception as e:
    #         print(f"❌ Failed to load embedding model: {e}")
    #         print("⚠️  Vector search features will be disabled")
    # else:
    #     print("⚠️ sentence-transformers library not found. Vector search features will be disabled.")

    yield
    
    # Shutdown
    if db_client:
        db_client.close()

def get_database():
    return database
