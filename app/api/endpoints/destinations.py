from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Dict, Any, Optional
from app.database import get_database
from bson import ObjectId

router = APIRouter()

@router.get("/destinations", response_model=List[Dict[str, Any]])
async def get_destinations(
    state_ids: Optional[str] = Query(None),
    db = Depends(get_database)
):
    """Get destinations, optionally filtered by state IDs"""
    try:
        # Build filter query
        filter_query = {}
        if state_ids:
            state_id_list = state_ids.split(',')
            filter_query["state_id"] = {"$in": state_id_list}
        
        destinations = await db.rich_destinations.find(filter_query).to_list(length=None)
        
        # Convert ObjectId to string, preserve custom id if exists
        for dest in destinations:
            if "_id" in dest:
                if "id" not in dest:
                    dest["id"] = str(dest["_id"])
                del dest["_id"]
        
        return destinations
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve destinations: {str(e)}")

@router.get("/destinations/{destination_id}", response_model=Dict[str, Any])
async def get_destination_details(destination_id: str, db = Depends(get_database)):
    """Get detailed information for a specific destination"""
    try:
        destination = await db.rich_destinations.find_one({"id": destination_id})
        
        if not destination:
            raise HTTPException(status_code=404, detail="Destination not found")
        
        # Convert ObjectId to string
        if "_id" in destination:
            if "id" not in destination:
                destination["id"] = str(destination["_id"])
            del destination["_id"]
        
        return destination
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve destination: {str(e)}")

@router.get("/destinations/{destination_id}/places", response_model=List[Dict[str, Any]])
async def get_places_by_destination(destination_id: str, db = Depends(get_database)):
    """Get all places for a specific destination"""
    try:
        places = await db.rich_places.find({"destination_id": destination_id}).to_list(length=None)
        
        # Convert ObjectId to string
        for place in places:
            if "_id" in place:
                if "id" not in place:
                    place["id"] = str(place["_id"])
                del place["_id"]
        
        return places
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve places: {str(e)}")

@router.get("/places", response_model=List[Dict[str, Any]])
async def get_places(
    destination_id: Optional[str] = Query(None),
    destination_ids: Optional[str] = Query(None),
    db = Depends(get_database)
):
    """Get places, optionally filtered by destination ID(s)"""
    try:
        # Build filter query
        filter_query = {}
        if destination_id:
            filter_query["destination_id"] = destination_id
        elif destination_ids:
            dest_id_list = destination_ids.split(',')
            filter_query["destination_id"] = {"$in": dest_id_list}
        
        places = await db.rich_places.find(filter_query).to_list(length=None)
        
        # Convert ObjectId to string
        for place in places:
            if "_id" in place:
                if "id" not in place:
                    place["id"] = str(place["_id"])
                del place["_id"]
        
        return places
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve places: {str(e)}")

@router.get("/places/{place_id}", response_model=Dict[str, Any])
async def get_place_details(place_id: str, db = Depends(get_database)):
    """Get detailed information for a specific place"""
    try:
        place = await db.rich_places.find_one({"id": place_id})
        
        if not place:
            raise HTTPException(status_code=404, detail="Place not found")
        
        # Convert ObjectId to string
        if "_id" in place:
            if "id" not in place:
                place["id"] = str(place["_id"])
            del place["_id"]
        
        return place
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve place: {str(e)}")

@router.get("/featured-itineraries", response_model=List[Dict[str, Any]])
async def get_featured_itineraries(db = Depends(get_database)):
    """Get all featured itineraries"""
    try:
        itineraries = await db.featured_itineraries.find({
            "is_featured": True, 
            "is_active": True
        }).to_list(length=None)
        
        # Convert ObjectId to string
        for itinerary in itineraries:
            if "_id" in itinerary:
                itinerary["_id"] = str(itinerary["_id"])
        
        return itineraries
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve featured itineraries: {str(e)}")

@router.get("/featured-itineraries/{itinerary_id}", response_model=Dict[str, Any])
async def get_featured_itinerary(itinerary_id: str, db = Depends(get_database)):
    """Get a specific featured itinerary by ID"""
    try:
        itinerary = await db.featured_itineraries.find_one({
            "id": itinerary_id, 
            "is_active": True
        })
        
        if not itinerary:
            raise HTTPException(status_code=404, detail="Featured itinerary not found")
        
        # Convert ObjectId to string
        if "_id" in itinerary:
            itinerary["_id"] = str(itinerary["_id"])
        
        return itinerary
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve featured itinerary: {str(e)}")