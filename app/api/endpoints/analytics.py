from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from datetime import datetime, timezone
from app.database import get_database

router = APIRouter()

# Basic analytics tracking endpoint (used by frontend)
@router.post("/analytics/track")
async def track_user_activity(
    event_data: Dict[str, Any],
    db = Depends(get_database)
):
    """Track basic user interactions for analytics"""
    try:
        # Add timestamp and basic validation
        activity_record = {
            **event_data,
            "timestamp": datetime.now(timezone.utc),
            "tracked_at": datetime.now(timezone.utc)
        }
        
        # Store in analytics collection
        await db.analytics.insert_one(activity_record)
        
        return {"status": "success", "message": "Activity tracked"}
        
    except Exception as e:
        # Analytics shouldn't break the app, so we log but don't fail
        print(f"Analytics tracking failed: {str(e)}")
        return {"status": "error", "message": "Failed to track activity"}