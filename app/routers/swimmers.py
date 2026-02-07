# -*- coding: utf-8 -*-
"""Swimmers router."""

from typing import List
from fastapi import APIRouter, HTTPException, Query, Path, Depends

from app.models import NageurSearchResponse, NageurWithNagesResponse, NageResponse
from app.dependencies import get_wrapper
from extranatapi.wrapper import Wrapper

router = APIRouter(prefix="/swimmers", tags=["swimmers"])


@router.get("/search", response_model=List[NageurSearchResponse])
async def search_swimmers(
    q: str = Query(..., min_length=4, description="Search query (minimum 4 characters)"),
    wrapper: Wrapper = Depends(get_wrapper)
):
    """Search for swimmers by name.
    
    Args:
        q: Search query string (minimum 4 characters)
        
    Returns:
        List of swimmers matching the search query
    """
    try:
        results = wrapper.search_swimmers(q)
        swimmers = []
        
        for nageur in results:
            swimmers.append(NageurSearchResponse(
                name=nageur.name,
                iuf=nageur.iuf,
                sexe=nageur.sexe
            ))
        
        return swimmers
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching swimmers: {str(e)}")


@router.get("/{iuf}/performances", response_model=NageurWithNagesResponse)
async def get_swimmer_best_performances(
    iuf: str = Path(..., description="FFN unique identifier"),
    wrapper: Wrapper = Depends(get_wrapper)
):
    """Get best performances for a swimmer.
    
    Args:
        iuf: FFN unique identifier (IUF)
        
    Returns:
        Swimmer with their best performances
    """
    try:
        nageur = wrapper.get_nageur_mpp(iuf)
        
        if nageur is None:
            raise HTTPException(status_code=404, detail=f"Swimmer with IUF {iuf} not found")
        
        nages = []
        for nage in nageur.nages:
            nages.append(NageResponse(
                name=nage.name,
                temps=nage.temps,
                classement=nage.classement if nage.classement != "na" else None,
                points=nage.points if nage.points != "na" else None,
                bassin=nage.bassin if nage.bassin != "na" else None,
                date=nage.date if nage.date != "na" else None
            ))
        
        return NageurWithNagesResponse(
            name=nageur.name,
            iuf=nageur.iuf,
            sexe=nageur.sexe,
            yearofbirth=nageur.yearofbirth if nageur.yearofbirth != "na" else None,
            age=nageur.age if nageur.age != "na" else None,
            nationality=nageur.nationality if nageur.nationality != "na" else None,
            nages=nages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching swimmer performances: {str(e)}")


@router.get("/{iuf}/performances/all", response_model=NageurWithNagesResponse)
async def get_swimmer_all_performances(
    iuf: str = Path(..., description="FFN unique identifier"),
    wrapper: Wrapper = Depends(get_wrapper)
):
    """Get all performances for a swimmer.
    
    Args:
        iuf: FFN unique identifier (IUF)
        
    Returns:
        Swimmer with all their performances
    """
    try:
        nageur = wrapper.get_nageur_all(iuf)
        
        if nageur is None:
            raise HTTPException(status_code=404, detail=f"Swimmer with IUF {iuf} not found")
        
        nages = []
        for nage in nageur.nages:
            nages.append(NageResponse(
                name=nage.name,
                temps=nage.temps,
                classement=nage.classement if nage.classement != "na" else None,
                points=nage.points if nage.points != "na" else None,
                bassin=nage.bassin if nage.bassin != "na" else None,
                date=nage.date if nage.date != "na" else None
            ))
        
        return NageurWithNagesResponse(
            name=nageur.name,
            iuf=nageur.iuf,
            sexe=nageur.sexe,
            yearofbirth=nageur.yearofbirth if nageur.yearofbirth != "na" else None,
            age=nageur.age if nageur.age != "na" else None,
            nationality=nageur.nationality if nageur.nationality != "na" else None,
            nages=nages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching swimmer performances: {str(e)}")
