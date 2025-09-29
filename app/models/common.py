from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from bson import ObjectId

class TravelFact(BaseModel):
    id: str
    title: str
    description: str
    icon: Optional[str] = None
    category: str  # "geography", "culture", "adventure", "food", "history"

class MediaContent(BaseModel):
    type: str  # "image", "video", "reel"
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    thumbnail: Optional[str] = None
    duration: Optional[int] = None  # for videos in seconds

class StateInfo(BaseModel):
    id: str
    name: str
    description: str
    coordinates: List[float]  # [longitude, latitude]
    region: str  # "North", "South", "East", "West", "Central", "Northeast"
    capital: str
    area_sq_km: float
    population: int
    languages: List[str]
    best_time_to_visit: str
    climate: str
    highlights: List[str]
    travel_facts: List[TravelFact]
    media_content: List[MediaContent]
    featured_destinations: List[str]  # destination IDs
    inspiration_quote: str
    travel_tips: List[str]
    created_at: datetime
    updated_at: datetime

class RichDestination(BaseModel):
    id: str
    name: str
    state_id: str
    description: str
    short_description: str
    coordinates: List[float]  # [longitude, latitude]
    category: List[str]  # ["hill-station", "beach", "heritage", "adventure"]
    rating: float
    review_count: int
    duration_days: int
    best_time: str
    travel_facts: List[TravelFact]
    media_content: List[MediaContent]
    highlights: List[str]
    activities: List[str]
    nearby_attractions: List[str]
    travel_tips: List[str]
    inspiration_content: str
    estimated_budget: Dict[str, float]  # {"budget": 5000, "mid": 10000, "luxury": 20000}
    accessibility: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

class RichPlace(BaseModel):
    id: str
    name: str
    destination_id: str
    description: str
    coordinates: List[float]  # [longitude, latitude]
    category: str  # "temple", "fort", "lake", "waterfall", "market"
    rating: float
    review_count: int
    entry_fee: Dict[str, float]  # {"adult": 50, "child": 25, "foreigner": 200}
    opening_hours: str
    visit_duration: str  # "2-3 hours"
    best_time: str
    travel_facts: List[TravelFact]
    media_content: List[MediaContent]
    activities: List[str]
    facilities: List[str]  # ["parking", "restaurant", "guide", "wheelchair_accessible"]
    travel_tips: List[str]
    nearby_places: List[str]
    crowd_levels: Dict[str, str]  # {"morning": "low", "afternoon": "high", "evening": "medium"}
    created_at: datetime
    updated_at: datetime

class ContentRequest(BaseModel):
    content_type: str  # "state", "destination", "place"
    content_id: str
    include_media: bool = True
    include_facts: bool = True

class ConversionFunnel(BaseModel):
    map_views: int
    destination_selections: int
    itinerary_creations: int
    bookings_initiated: int

class UserJourneyAnalytics(BaseModel):
    conversion_funnel: ConversionFunnel
    drop_off_points: List[Dict[str, Any]]
    popular_user_flows: List[Dict[str, Any]]

class ContentPerformance(BaseModel):
    most_viewed_destinations: List[Dict[str, Any]]
    community_content_engagement: Dict[str, Any]
    ai_recommendation_accuracy: float

class SearchInsights(BaseModel):
    popular_queries: List[Dict[str, Any]]
    zero_result_queries: List[str]
    semantic_search_performance: Dict[str, float]

class AnalyticsResponse(BaseModel):
    user_journey_analytics: UserJourneyAnalytics
    content_performance: ContentPerformance
    search_insights: SearchInsights

class SearchQuery(BaseModel):
    query: str = Field(description="Natural language search query")
    filters: Optional[Dict[str, Any]] = None
    limit: int = Field(default=10, ge=1, le=50)
    include_score: bool = Field(default=True)

class SemanticSearchResult(BaseModel):
    id: str
    name: str
    description: str
    type: str  # destination, place
    similarity_score: Optional[float] = None
    coordinates: Optional[Dict[str, float]] = None
    additional_data: Dict[str, Any] = Field(default_factory=dict)

class PersonalizedRecommendation(BaseModel):
    id: str
    name: str
    description: str
    type: str
    recommendation_score: float
    reason: str
    similar_to: Optional[List[str]] = None
    user_match_factors: List[str] = Field(default_factory=list)

class RecommendationRequest(BaseModel):
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    limit: int = Field(default=10, ge=1, le=20)

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class AIAssistantRequest(BaseModel):
    query: str
    context: Dict[str, Any]

class AIContextualSuggestionsRequest(BaseModel):
    user_context: Dict[str, Any]

class AISmartGuidanceRequest(BaseModel):
    current_state: Dict[str, Any]

class AIResponse(BaseModel):
    message: str
    suggestions: List[Dict[str, Any]]
    confidence: float
    followUpQuestions: Optional[List[str]] = None
    actionableItems: Optional[List[Dict[str, Any]]] = None
    conversationId: str
    responseType: str

class SmartSuggestion(BaseModel):
    id: str
    title: str
    description: str
    action: str
    priority: str
    confidence: float
    context: Dict[str, Any]
    reasoning: str

class SmartGuidanceResponse(BaseModel):
    guidance: str
    nextSteps: List[str]
    tips: List[str]
