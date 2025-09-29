from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from app.database import get_database

router = APIRouter()

# Essential GeoJSON endpoint for states (used by frontend)
@router.get("/geojson-states", response_model=List[Dict[str, Any]])
async def get_states_geojson(db = Depends(get_database)):
    """Get GeoJSON data for Indian states - used by frontend map"""
    try:
        # Fetch states with geometry data for map rendering
        states_cursor = db.states.find(
            {"geometry": {"$exists": True}},
            {
                "id": 1,
                "name": 1,
                "geometry": 1,
                "properties": 1,
                "_id": 0
            }
        )
        
        states = await states_cursor.to_list(None)
        
        # Transform to GeoJSON Feature format
        geojson_features = []
        for state in states:
            if state.get("geometry"):
                feature = {
                    "type": "Feature",
                    "id": state["id"],
                    "properties": {
                        "state_id": state["id"],
                        "name": state["name"],
                        **state.get("properties", {})
                    },
                    "geometry": state["geometry"]
                }
                geojson_features.append(feature)
        
        return geojson_features
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch states GeoJSON: {str(e)}")