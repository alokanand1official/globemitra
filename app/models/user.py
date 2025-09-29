from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

class DeviceInfo(BaseModel):
    type: str = Field(description="desktop, mobile, or tablet")
    screen_size: Optional[Dict[str, int]] = None
    user_agent: Optional[str] = None
    location: Optional[Dict[str, str]] = None  # country, state with user consent

class MapInteractionData(BaseModel):
    map_zoom_level: Optional[float] = None
    map_center: Optional[Dict[str, float]] = None  # lat, lng
    clicked_poi: Optional[str] = None
    interaction_type: Optional[str] = None  # zoom, pan, marker_click

class SearchData(BaseModel):
    search_query: str
    search_filters: Optional[List[str]] = None
    results_clicked: Optional[List[str]] = None
    results_count: Optional[int] = None

class ActivityData(BaseModel):
    # Map interactions
    map_interaction: Optional[MapInteractionData] = None
    
    # Content interactions
    destination_id: Optional[str] = None
    place_id: Optional[str] = None
    time_spent_viewing: Optional[int] = None  # milliseconds
    actions_taken: Optional[List[str]] = None
    
    # Search behavior
    search_data: Optional[SearchData] = None
    
    # Journey building
    step_completed: Optional[str] = None
    selections_made: Optional[List[str]] = None
    preferences_set: Optional[Dict[str, Any]] = None

class UserActivity(BaseModel):
    session_id: str
    user_id: Optional[str] = None  # null for anonymous users
    activity_type: str = Field(description="map_interaction, destination_view, place_click, search, itinerary_create, etc.")
    data: ActivityData
    device_info: Optional[DeviceInfo] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserPreferenceData(BaseModel):
    preferred_budget_range: Optional[Dict[str, float]] = None  # min, max
    travel_style: Optional[List[str]] = None
    group_type: Optional[str] = None  # friends, family, solo, couple
    activity_level: Optional[str] = None
    accommodation_preference: Optional[List[str]] = None
    transportation: Optional[List[str]] = None

class BehaviorPatterns(BaseModel):
    most_viewed_destinations: Optional[List[str]] = None
    average_session_duration: Optional[int] = None
    preferred_viewing_times: Optional[List[str]] = None
    interaction_heatmap: Optional[Dict[str, Any]] = None
    conversion_funnel: Optional[Dict[str, int]] = None

class AIInsights(BaseModel):
    personality_type: Optional[str] = None
    recommendation_affinity: Optional[float] = None
    similar_user_cluster: Optional[str] = None
    predicted_next_interests: Optional[List[str]] = None

class UserProfile(BaseModel):
    user_id: Optional[str] = None
    session_id: Optional[str] = None  # For anonymous users
    travel_preferences: Optional[UserPreferenceData] = None
    behavior_patterns: Optional[BehaviorPatterns] = None
    ai_insights: Optional[AIInsights] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserContentData(BaseModel):
    # Reviews
    rating: Optional[float] = None
    review_text: Optional[str] = None
    photos: Optional[List[str]] = None
    
    # Tips
    tip_text: Optional[str] = None
    tip_category: Optional[str] = None
    
    # Questions/Answers
    question: Optional[str] = None
    answer: Optional[str] = None
    
    # Shared itineraries
    itinerary_data: Optional[Dict[str, Any]] = None
    privacy_level: Optional[str] = "public"  # public, friends, private

class EngagementMetrics(BaseModel):
    likes: int = 0
    comments: int = 0
    shares: int = 0
    helpfulness_votes: int = 0

class UserContent(BaseModel):
    user_id: str
    content_type: str = Field(description="review, photo, tip, itinerary_share, question, answer")
    target_type: str = Field(description="destination, place, itinerary")
    target_id: str
    content: UserContentData
    engagement_metrics: EngagementMetrics = Field(default_factory=EngagementMetrics)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
