# -*- coding: utf-8 -*-
"""Clubs router."""

from typing import List
from fastapi import APIRouter, HTTPException, Query, Depends

from app.models import ClubSearchResponse
from app.dependencies import get_wrapper
from extranatapi.wrapper import Wrapper

router = APIRouter(prefix="/clubs", tags=["clubs"])


@router.get("/search", response_model=List[ClubSearchResponse])
async def search_clubs(
    q: str = Query(..., min_length=4, description="Search query (minimum 4 characters)"),
    wrapper: Wrapper = Depends(get_wrapper)
):
    """Search for clubs by name.
    
    Args:
        q: Search query string (minimum 4 characters)
        
    Returns:
        List of clubs matching the search query
    """
    try:
        results = wrapper.search_clubs(q)
        clubs = []
        
        for club in results:
            clubs.append(ClubSearchResponse(
                idclub=club.idclub,
                name=club.name
            ))
        
        return clubs
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching clubs: {str(e)}")
