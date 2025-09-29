from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .database import lifespan, get_database
from .config import allowed_origins
from .api.routers import api_router
from datetime import datetime, timezone

app = FastAPI(
    title="GlobeMitra API",
    description="Backend API for GlobeMitra Travel Assistant",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "GlobeMitra API is running! 🚀"}

@app.get("/health")
async def health_check(db = Depends(get_database)):
    try:
        # Test database connection
        await db.command('ping')
        return {"status": "healthy", "database": "connected", "timestamp": datetime.now(timezone.utc)}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e), "timestamp": datetime.now(timezone.utc)}

app.include_router(api_router, prefix="/api")
