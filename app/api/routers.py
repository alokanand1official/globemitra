from fastapi import APIRouter

from .endpoints import trips
from .endpoints import destinations
from .endpoints import states
from .endpoints import map
from .endpoints import analytics
from .endpoints import ai

api_router = APIRouter()

api_router.include_router(trips.router)
api_router.include_router(destinations.router)
api_router.include_router(states.router)
api_router.include_router(map.router)
api_router.include_router(analytics.router)
api_router.include_router(ai.router)