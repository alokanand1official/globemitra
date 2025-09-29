from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Dict, Any, Optional
from bson import ObjectId
from datetime import datetime, timezone
import json
import google.generativeai as genai
from pydantic import BaseModel
from app.models.trip import TripConfiguration, GeneratedItinerary
from app.database import get_database

router = APIRouter()

# Request models for new endpoints
class CreateTripRequest(BaseModel):
    selected_places: List[str]  # List of place IDs
    selected_destinations: List[str]  # List of destination IDs  
    state_id: str
    days: int = 3
    travelers: int = 2
    budget: str = "moderate"

class TripResponse(BaseModel):
    trip_id: str
    status: str

# Save or update trip configuration
@router.post("/trips/configure", response_model=Dict[str, str])
async def save_trip_configuration(config: TripConfiguration, db = Depends(get_database)):
    """Save trip configuration to database"""
    try:
        config_dict = config.model_dump()
        config_dict["updated_at"] = datetime.now(timezone.utc)
        
        if config.trip_id:
            result = await db.trips.update_one({"_id": ObjectId(config.trip_id)}, {"$set": config_dict})
            if result.matched_count == 0:
                raise HTTPException(status_code=404, detail="Trip not found")
            trip_id = config.trip_id
        else:
            result = await db.trips.insert_one(config_dict)
            trip_id = str(result.inserted_id)
        
        return {"trip_id": trip_id, "status": "saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save trip configuration: {str(e)}")

# Get trip configuration
@router.get("/trips/{trip_id}", response_model=TripConfiguration)
async def get_trip_configuration(trip_id: str, db = Depends(get_database)):
    """Retrieve trip configuration by ID"""
    try:
        trip = await db.trips.find_one({"_id": ObjectId(trip_id)})
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        
        trip["trip_id"] = str(trip["_id"])
        del trip["_id"]
        return TripConfiguration(**trip)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve trip: {str(e)}")

# NEW: Create trip with selected places and generate itinerary 
@router.post("/trips/create", response_model=TripResponse)
async def create_trip_with_itinerary(request: CreateTripRequest, db = Depends(get_database)):
    """Create a trip with selected places and generate itinerary using Gemini AI"""
    try:
        # Find actual places and destinations from database
        matched_places = []
        matched_destinations = []
        
        # Get place details
        for place_id in request.selected_places:
            # Try both id formats - string ID and ObjectId
            place = await db.rich_places.find_one({"id": place_id})
            if not place:
                try:
                    # Try as ObjectId if string ID didn't work
                    place = await db.rich_places.find_one({"_id": ObjectId(place_id)})
                except:
                    # If ObjectId conversion fails, continue to next place
                    continue
            if place:
                matched_places.append({
                    "id": place["id"],
                    "name": place["name"],
                    "destination_id": place.get("destination_id", ""),
                    "description": place.get("description", ""),
                    "category": place.get("category", "attraction"),
                    "rating": place.get("rating", 4.0),
                    "coordinates": place.get("coordinates", {}),
                    "estimated_time": place.get("estimated_time", 120),
                    "entry_fee": place.get("entry_fee", 0)
                })
        
        # Get destination details
        for dest_id in request.selected_destinations:
            # Try both id formats - string ID and ObjectId
            dest = await db.rich_destinations.find_one({"id": dest_id})
            if not dest:
                try:
                    # Try as ObjectId if string ID didn't work
                    dest = await db.rich_destinations.find_one({"_id": ObjectId(dest_id)})
                except:
                    # If ObjectId conversion fails, continue to next destination
                    continue
            if dest:
                matched_destinations.append({
                    "id": dest["id"],
                    "name": dest["name"],
                    "state": dest.get("state", request.state_id),
                    "description": dest.get("description", ""),
                    "rating": dest.get("rating", 4.0),
                    "coordinates": dest.get("coordinates", {}),
                    "duration_days": dest.get("duration_days", 1)
                })
        
        # Create trip data for AI generation
        trip_data = {
            "places": matched_places,
            "destinations": matched_destinations,
            "days": request.days,
            "travelers": request.travelers,
            "budget": request.budget,
            "state_id": request.state_id
        }
        
        # Generate itinerary with Gemini AI
        itinerary_data = await generate_itinerary_with_gemini(trip_data)
        
        # Store trip with generated itinerary in database
        trip_document = {
            "selected_places": matched_places,
            "selected_destinations": matched_destinations,
            "state_id": request.state_id,
            "days": request.days,
            "travelers": request.travelers,
            "budget": request.budget,
            "generated_itinerary": itinerary_data,
            "created_at": datetime.now(timezone.utc),
            "status": "completed"
        }
        
        # Insert trip into database
        result = await db.trips.insert_one(trip_document)
        trip_id = str(result.inserted_id)
        
        return TripResponse(trip_id=trip_id, status="created")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create trip: {str(e)}")

# NEW: Get trip details by ID
@router.get("/trips/{trip_id}/details")
async def get_trip_details(trip_id: str, db = Depends(get_database)):
    """Get complete trip details including generated itinerary by trip ID"""
    try:
        trip = await db.trips.find_one({"_id": ObjectId(trip_id)})
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        
        # Convert ObjectId to string
        trip["trip_id"] = str(trip["_id"])
        del trip["_id"]
        
        return trip
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve trip details: {str(e)}")

# REMOVED: Old generate_itinerary_from_places endpoint - replaced by create_trip_with_itinerary
# REMOVED: Old get_itinerary endpoint - replaced by get_trip_details

# Helper function for Gemini AI integration
async def generate_itinerary_with_gemini(trip_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate itinerary using Gemini AI"""
    try:
        # Create prompt for Gemini
        places_info = "\n".join([f"- {p['name']}: {p['description']}" for p in trip_data["places"]])
        
        prompt = f"""
        Create a detailed {trip_data['days']}-day travel itinerary for {trip_data['travelers']} travelers with a {trip_data['budget']} budget.

        Places to visit:
        {places_info}

        Generate a JSON response with this exact structure:
        {{
            "itinerary": [
                {{
                    "day": 1,
                    "date": "Day 1",
                    "places": ["Place Name 1", "Place Name 2"],
                    "activities": ["Activity 1", "Activity 2"],
                    "estimated_cost": 2000,
                    "travel_time": "2 hours"
                }}
            ],
            "total_cost": 15000,
            "total_duration": 24,
            "overview": "Brief trip overview",
            "tips": ["Tip 1", "Tip 2", "Tip 3"]
        }}

        Respond ONLY with valid JSON.
        """
        
        # Initialize Gemini model with fallback
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
        except:
            try:
                model = genai.GenerativeModel('gemini-pro')
            except:
                # If no model available, return fallback immediately
                raise ValueError("No Gemini model available")
        
        response = model.generate_content(prompt)
        
        # Parse JSON response
        response_text = response.text
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        
        if json_start != -1 and json_end != -1:
            json_content = response_text[json_start:json_end]
            return json.loads(json_content)
        else:
            raise ValueError("No valid JSON found in Gemini response")
            
    except Exception as e:
        # Return fallback itinerary
        return {
            "itinerary": [
                {
                    "day": 1,
                    "date": "Day 1",
                    "places": [p["name"] for p in trip_data["places"][:2]],
                    "activities": ["Sightseeing", "Local cuisine"],
                    "estimated_cost": 2000,
                    "travel_time": "4 hours"
                }
            ],
            "total_cost": 15000 * trip_data["travelers"],
            "total_duration": trip_data["days"] * 8,
            "overview": f"A {trip_data['days']}-day adventure exploring beautiful destinations",
            "tips": ["Pack comfortable shoes", "Carry camera", "Try local food"]
        }