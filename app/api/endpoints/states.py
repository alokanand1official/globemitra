from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Dict, Any, Optional
from app.database import get_database
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/states", response_model=List[Dict[str, Any]])
async def get_all_states(db = Depends(get_database)):
    """Get all states with basic information"""
    try:
        # Get states from the states collection
        states_cursor = db.states.find({}, {
            "_id": 1,
            "name": 1,
            "state_code": 1,
            "description": 1,
            "image_url": 1,
            "popular_destinations": 1,
            "best_time_to_visit": 1,
            "coordinates": 1
        })
        
        states = []
        async for state in states_cursor:
            state_data = {
                "id": str(state["_id"]),
                "name": state.get("name", ""),
                "state_code": state.get("state_code", ""),
                "description": state.get("description", ""),
                "image_url": state.get("image_url", ""),
                "popular_destinations": state.get("popular_destinations", []),
                "best_time_to_visit": state.get("best_time_to_visit", ""),
                "coordinates": state.get("coordinates", {})
            }
            states.append(state_data)
        
        logger.info(f"✅ Retrieved {len(states)} states")
        return states
    
    except Exception as e:
        logger.error(f"❌ Failed to retrieve states: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve states: {str(e)}")

@router.get("/states/{state_id}", response_model=Dict[str, Any])
async def get_state_details(state_id: str, db = Depends(get_database)):
    """Get detailed information about a specific state"""
    try:
        # Get state details
        state = await db.states.find_one({"_id": ObjectId(state_id)})
        
        if not state:
            raise HTTPException(status_code=404, detail="State not found")
        
        # Get destinations count for this state
        destinations_count = await db.destinations.count_documents({"state_id": state_id})
        
        state_data = {
            "id": str(state["_id"]),
            "name": state.get("name", ""),
            "state_code": state.get("state_code", ""),
            "description": state.get("description", ""),
            "image_url": state.get("image_url", ""),
            "popular_destinations": state.get("popular_destinations", []),
            "best_time_to_visit": state.get("best_time_to_visit", ""),
            "coordinates": state.get("coordinates", {}),
            "destinations_count": destinations_count,
            "tourism_info": state.get("tourism_info", {}),
            "travel_tips": state.get("travel_tips", [])
        }
        
        logger.info(f"✅ Retrieved state details for {state_data['name']}")
        return state_data
    
    except Exception as e:
        logger.error(f"❌ Failed to retrieve state details: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve state details: {str(e)}")

@router.get("/states/{state_id}/destinations", response_model=List[Dict[str, Any]])
async def get_destinations_by_state(
    state_id: str, 
    limit: Optional[int] = Query(50, description="Maximum number of destinations to return"),
    offset: Optional[int] = Query(0, description="Number of destinations to skip"),
    db = Depends(get_database)
):
    """Get destinations for a specific state"""
    try:
        # Verify state exists
        state = await db.states.find_one({"_id": ObjectId(state_id)})
        if not state:
            raise HTTPException(status_code=404, detail="State not found")
        
        # Get destinations for this state
        destinations_cursor = db.destinations.find(
            {"state_id": state_id},
            {
                "_id": 1,
                "name": 1,
                "description": 1,
                "coordinates": 1,
                "type": 1,
                "popularity_score": 1,
                "rating": 1,
                "image_url": 1,
                "best_time_to_visit": 1,
                "duration": 1,
                "state_id": 1
            }
        ).skip(offset).limit(limit)
        
        destinations = []
        async for dest in destinations_cursor:
            destination_data = {
                "id": str(dest["_id"]),
                "name": dest.get("name", ""),
                "description": dest.get("description", ""),
                "coordinates": dest.get("coordinates", {}),
                "type": dest.get("type", ""),
                "popularity_score": dest.get("popularity_score", 0),
                "rating": dest.get("rating", 0),
                "image_url": dest.get("image_url", ""),
                "best_time_to_visit": dest.get("best_time_to_visit", ""),
                "duration": dest.get("duration", ""),
                "state_id": dest.get("state_id", "")
            }
            destinations.append(destination_data)
        
        logger.info(f"✅ Retrieved {len(destinations)} destinations for state {state['name']}")
        return destinations
    
    except Exception as e:
        logger.error(f"❌ Failed to retrieve destinations for state: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve destinations for state: {str(e)}")

@router.get("/geojson-states", response_model=List[Dict[str, Any]])
async def get_geojson_states(db = Depends(get_database)):
    """Get GeoJSON data for all states"""
    try:
        geojson_cursor = db.geojson_states.find({}, {
            "_id": 1,
            "type": 1,
            "properties": 1,
            "geometry": 1
        })
        
        geojson_data = []
        async for geojson in geojson_cursor:
            geojson_item = {
                "id": str(geojson["_id"]),
                "type": geojson.get("type", "Feature"),
                "properties": geojson.get("properties", {}),
                "geometry": geojson.get("geometry", {})
            }
            geojson_data.append(geojson_item)
        
        logger.info(f"✅ Retrieved GeoJSON data for {len(geojson_data)} states")
        return geojson_data
    
    except Exception as e:
        logger.error(f"❌ Failed to retrieve GeoJSON states: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve GeoJSON states: {str(e)}")

@router.get("/platform-stats", response_model=Dict[str, Any])
async def get_platform_stats(db = Depends(get_database)):
    """Get platform-wide statistics"""
    try:
        # Get counts from all collections
        states_count = await db.states.count_documents({})
        destinations_count = await db.destinations.count_documents({})
        places_count = await db.places.count_documents({})
        trips_count = await db.trips.count_documents({})
        
        # Get some additional stats
        popular_destinations = await db.destinations.find(
            {"popularity_score": {"$gte": 4.0}},
            {"name": 1, "state_id": 1, "popularity_score": 1}
        ).limit(10).to_list(length=10)
        
        stats = {
            "total_states": states_count,
            "total_destinations": destinations_count,
            "total_places": places_count,
            "total_trips": trips_count,
            "popular_destinations": [
                {
                    "id": str(dest["_id"]),
                    "name": dest.get("name", ""),
                    "state_id": dest.get("state_id", ""),
                    "popularity_score": dest.get("popularity_score", 0)
                }
                for dest in popular_destinations
            ]
        }
        
        logger.info("✅ Retrieved platform statistics")
        return stats
    
    except Exception as e:
        logger.error(f"❌ Failed to retrieve platform stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve platform stats: {str(e)}")