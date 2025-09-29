from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime, date

class TravelerInfo(BaseModel):
    adults: int = Field(ge=1, le=20)
    children: int = Field(ge=0, le=10)

class Travelers(BaseModel):
    adults: int = Field(ge=1, le=20)
    children: int = Field(ge=0, le=10)

class TravelDates(BaseModel):
    start_date: str
    end_date: str
    duration_days: int
    
    @field_validator('start_date')
    @classmethod
    def validate_start_date_format(cls, v):
        """Validate start_date is in correct format"""
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError('Date must be in YYYY-MM-DD format')
    
    @field_validator('end_date')
    @classmethod
    def validate_end_after_start(cls, v, info):
        """Ensure end_date is after start_date"""
        if hasattr(info, 'data') and info.data and 'start_date' in info.data:
            start = datetime.strptime(info.data['start_date'], '%Y-%m-%d')
            end = datetime.strptime(v, '%Y-%m-%d')
            if end <= start:
                raise ValueError('End date must be after start date')
        return v

class Budget(BaseModel):
    min_budget: float
    max_budget: float
    currency: str = "INR"
    per_person: bool = True

class BudgetRange(BaseModel):
    min_budget: float
    max_budget: float
    currency: str = "INR"
    per_person: bool = True

class Destination(BaseModel):
    id: str
    name: str
    state: str
    country: str = "India"
    rating: float
    duration_days: int
    description: Optional[str] = None
    image_url: Optional[str] = None
    coordinates: Optional[Dict[str, float]] = None

class Place(BaseModel):
    id: str
    name: str
    destination_id: str
    category: str
    rating: float
    description: Optional[str] = None
    address: Optional[str] = None
    coordinates: Optional[Dict[str, float]] = None
    estimated_time: Optional[int] = None
    entry_fee: Optional[float] = None

class UserPreferences(BaseModel):
    travel_style: Optional[str] = None
    interests: List[str] = Field(default_factory=list)
    occasion: Optional[str] = None
    activity_level: Optional[str] = None
    accommodation_type: Optional[str] = None
    food_preferences: List[str] = Field(default_factory=list)
    transportation_mode: List[str] = Field(default_factory=list)
    special_requirements: Optional[str] = None
    must_visit_types: List[str] = Field(default_factory=list)

class TripConfiguration(BaseModel):
    trip_id: Optional[str] = None
    travelers: Travelers
    travel_dates: TravelDates
    budget: Budget
    selected_destinations: List[Destination]
    selected_places: List[Place]
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class DayActivity(BaseModel):
    time: str
    activity: str
    place: str
    duration: int
    description: str
    estimated_cost: Optional[float] = None
    coordinates: Optional[Dict[str, float]] = None

class DayItinerary(BaseModel):
    day: int
    date: date
    city: str
    activities: List[DayActivity]
    total_estimated_cost: float
    notes: Optional[str] = None

class GeneratedItinerary(BaseModel):
    trip_id: str
    itinerary: List[DayItinerary]
    total_cost: float
    total_duration: int
    overview: str
    tips: List[str]
    generated_at: datetime = Field(default_factory=datetime.utcnow)
