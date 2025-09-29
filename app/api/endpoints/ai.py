from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.common import SemanticSearchResult, SearchQuery
from app.database import get_database, embedding_model
import numpy as np

router = APIRouter()

HAS_NUMPY = True

@router.post("/search/semantic", response_model=List[SemanticSearchResult])
async def semantic_search(search_query: SearchQuery, db = Depends(get_database)):
    """
    Perform semantic search using sentence embeddings
    When MongoDB Vector Search is available, this will use it.
    For now, using sentence-transformers for semantic similarity.
    """
    try:
        if not embedding_model:
            raise HTTPException(status_code=503, detail="Vector search not available - embedding model not loaded")
        
        # Generate query embedding
        query_embedding = embedding_model.encode(search_query.query)
        
        # Get all destinations and places for similarity comparison
        # In production, this would use MongoDB Vector Search for efficiency
        destinations = await db.rich_destinations.find().to_list(length=None)
        places = await db.rich_places.find().to_list(length=None)
        
        results = []
        
        # Search destinations
        for dest in destinations:
            # Create searchable content
            searchable_text = f"{dest['name']} {dest['description']} {dest.get('state', '')} {' '.join(dest.get('categories', []))}"
            
            # Calculate similarity
            content_embedding = embedding_model.encode(searchable_text)
            if HAS_NUMPY:
                similarity = np.dot(query_embedding, content_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(content_embedding)
                )
            else:
                similarity = 0.0  # Fallback when numpy not available
            
            if similarity > 0.3:  # Threshold for relevance
                results.append(SemanticSearchResult(
                    id=str(dest['_id']),
                    name=dest['name'],
                    description=dest['description'],
                    type='destination',
                    similarity_score=float(similarity) if search_query.include_score else None,
                    coordinates=dest.get('coordinates'),
                    additional_data={
                        'state': dest.get('state'),
                        'rating': dest.get('rating'),
                        'duration_days': dest.get('duration_days')
                    }
                ))
        
        # Search places
        for place in places:
            searchable_text = f"{place['name']} {place['description']} {place.get('category', '')}"
            
            content_embedding = embedding_model.encode(searchable_text)
            if HAS_NUMPY:
                similarity = np.dot(query_embedding, content_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(content_embedding)
                )
            else:
                similarity = 0.0  # Fallback when numpy not available
            
            if similarity > 0.3:
                results.append(SemanticSearchResult(
                    id=str(place['_id']),
                    name=place['name'],
                    description=place['description'],
                    type='place',
                    similarity_score=float(similarity) if search_query.include_score else None,
                    coordinates=place.get('coordinates'),
                    additional_data={
                        'category': place.get('category'),
                        'rating': place.get('rating'),
                        'estimated_time': place.get('estimated_time'),
                        'entry_fee': place.get('entry_fee')
                    }
                ))
        
        # Sort by similarity score and apply limit
        results.sort(key=lambda x: x.similarity_score or 0, reverse=True)
        results = results[:search_query.limit]
        
        return results
    
    except Exception as e:
        print(f"❌ Semantic search error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Semantic search failed: {str(e)}")