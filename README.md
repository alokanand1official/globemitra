# GlobeMitra AI Backend

FastAPI backend with MongoDB Atlas and Google Gemini AI integration for intelligent travel planning.

## Tech Stack

- **FastAPI** - Modern async Python web framework
- **MongoDB Atlas** - Cloud document database with Motor async driver
- **Google Gemini AI** - AI-powered itinerary generation and optimization
- **Pydantic** - Data validation and serialization
- **Docker** - Containerization support

## Quick Setup

### 1. Environment Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration
```bash
cp .env.example .env
# Edit .env with your configuration:
```

```env
# MongoDB Atlas (provided)
MONGODB_URL=mongodb+srv://devServerAccess:DH5ZEd8rAAHolvxA@rootdatabase.yojxkcd.mongodb.net/trippilot

# Google Gemini AI (required - get from https://makersuite.google.com/app/apikey)
GEMINI_API_KEY=your-gemini-api-key-here

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true

# CORS (adjust for your frontend)
ALLOWED_ORIGINS=["http://localhost:8080","http://localhost:3000"]
```

### 3. Start Server
```bash
# Development
python main.py

# Or with uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Verify Setup
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Test Endpoint: http://localhost:8000/api/destinations

## Database Schema

The MongoDB database is pre-populated with comprehensive travel data:

### Collections

#### `states` - Indian States
```json
{
  "_id": "ObjectId",
  "id": "HP", 
  "name": "Himachal Pradesh",
  "coordinates": [32.0, 77.1],
  "boundaries": [...],
  "travel_season": "March-June, Sep-Dec",
  "description": "..."
}
```

#### `destinations` - Cities/Destinations
```json
{
  "_id": "ObjectId",
  "id": "manali",
  "name": "Manali",
  "state_id": "HP",
  "coordinates": [32.2431, 77.1892],
  "category": "hill_station",
  "attractions": [...],
  "travel_season": "..."
}
```

#### `places` - Specific Places/Attractions
```json
{
  "_id": "ObjectId", 
  "id": "solang_valley",
  "name": "Solang Valley",
  "destination_id": "manali",
  "coordinates": [32.2663, 77.1501],
  "category": "adventure",
  "activities": ["paragliding", "skiing"],
  "visit_duration": 240
}
```

#### `trips` - User Trip Configurations
```json
{
  "_id": "ObjectId",
  "travelers": {"adults": 2, "children": 0},
  "travel_dates": {
    "start_date": "2025-09-01",
    "end_date": "2025-09-05", 
    "duration_days": 4
  },
  "budget": {
    "min_budget": 15000,
    "max_budget": 25000,
    "currency": "INR",
    "per_person": true
  },
  "selected_destinations": [...],
  "selected_places": [...]
}
```

## API Endpoints

### Core Data
- `GET /api/states` - Get all Indian states with boundaries
- `GET /api/destinations` - Get destinations with filtering
- `GET /api/destinations/{id}/places` - Get places within destination

### Trip Management  
- `POST /api/trips/configure` - Save trip configuration
- `GET /api/trips/{trip_id}` - Retrieve trip configuration
- `POST /api/trips/{trip_id}/generate-itinerary` - Generate AI-powered itinerary
- `GET /api/trips/{trip_id}/itinerary` - Get generated itinerary

### System
- `GET /` - API status
- `GET /health` - Health check with database connectivity
- `GET /docs` - Interactive API documentation

## AI Integration

### Gemini AI Features
- **Intelligent Itinerary Generation**: Context-aware day-wise planning
- **Budget Optimization**: Cost-effective activity recommendations  
- **Local Insights**: Cultural and seasonal recommendations
- **Dynamic Scheduling**: Realistic timeframes and logistics

### Sample AI Output
```json
{
  "itinerary": [
    {
      "day": 1,
      "date": "2025-09-01",
      "city": "Manali", 
      "activities": [
        {
          "time": "09:00",
          "activity": "Visit Solang Valley",
          "duration": 240,
          "estimated_cost": 2000,
          "description": "Adventure sports and scenic beauty"
        }
      ]
    }
  ],
  "total_cost": 15000,
  "overview": "4-day Himachal adventure...",
  "tips": ["Best time to visit...", "Local transportation..."]
}
```

## Development Commands

```bash
# Start development server
python main.py

# Initialize database (if needed)
python init_db.py

# Seed fresh data  
python seed_states_data.py

# Production server
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Docker Deployment

```bash
# Build and run
docker build -t globemitra-backend .
docker run -p 8000:8000 --env-file .env globemitra-backend

# Using docker-compose
docker-compose up -d
```

## Error Handling & Monitoring

### Health Checks
The `/health` endpoint verifies:
- MongoDB connectivity
- API responsiveness  
- Service dependencies

### Fallback Systems
- AI generation failures → basic itinerary templates
- Database errors → automatic retry with exponential backoff
- Validation errors → detailed Pydantic error responses

## Security Features

- **CORS Protection**: Configurable allowed origins
- **Input Validation**: Comprehensive Pydantic models
- **Environment-based Config**: Sensitive data protection
- **Non-root Docker User**: Container security
- **MongoDB Atlas Security**: Managed database with encryption

## Production Deployment

### Environment Variables
```env
DEBUG=false
HOST=0.0.0.0
PORT=8000
MONGODB_URL=your-production-mongodb-url
GEMINI_API_KEY=your-production-gemini-key
ALLOWED_ORIGINS=["https://your-frontend-domain.com"]
```

### Scaling Considerations
- Multiple worker processes with uvicorn
- Load balancing for high availability
- MongoDB replica sets for redundancy
- API rate limiting implementation
- Caching layer for frequently accessed data

## Troubleshooting

### Common Issues

**MongoDB Connection Failed**
```bash
# Check connection string
echo $MONGODB_URL

# Test connectivity
python -c "import pymongo; pymongo.MongoClient('$MONGODB_URL').admin.command('ping')"
```

**Gemini API Issues**  
```bash
# Verify API key
echo $GEMINI_API_KEY

# Test API access
curl -H "x-goog-api-key: $GEMINI_API_KEY" \
     https://generativelanguage.googleapis.com/v1/models
```

**CORS Errors**
- Add your frontend URL to `ALLOWED_ORIGINS` in `.env`
- Restart the server after configuration changes

### Debug Mode
```bash
export DEBUG=true
python main.py
```

This enables detailed error messages and request logging for troubleshooting.