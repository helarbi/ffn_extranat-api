# -*- coding: utf-8 -*-
"""Teams, seasons, and ratings router."""

from typing import List
from fastapi import APIRouter, HTTPException, Path, Query, Depends

from app.models import (
    SaisonResponse, CompetitionResponse, NageurWithNagesResponse, NageResponse,
    NageNameResponse, CotationRequest
)
from app.dependencies import get_wrapper, get_cotation
from extranatapi.wrapper import Wrapper
from extranatapi.cotation import Cotation, COTATION_MESSIEURS, COTATION_DAMES
from extranatapi.base import ItemsName
from extranatapi.nageur import Nageur

router = APIRouter(tags=["teams"])


@router.get("/seasons/{club_id}/{year}", response_model=SaisonResponse)
async def get_season(
    club_id: str = Path(..., description="Club ID"),
    year: str = Path(..., description="Season year"),
    wrapper: Wrapper = Depends(get_wrapper)
):
    """Get season results for a club.
    
    Args:
        club_id: The club identifier
        year: Season year
        
    Returns:
        Season with all competitions and results
    """
    try:
        saison = wrapper.get_saison(club_id, year)
        
        competitions = []
        for comp in saison._Saison__competitions__:
            nageurs = []
            for nageur in comp.nageurs:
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
                
                nageurs.append(NageurWithNagesResponse(
                    name=nageur.name,
                    iuf=nageur.iuf,
                    sexe=nageur.sexe,
                    yearofbirth=nageur.yearofbirth if nageur.yearofbirth != "na" else None,
                    age=nageur.age if nageur.age != "na" else None,
                    nationality=nageur.nationality if nageur.nationality != "na" else None,
                    nages=nages
                ))
            
            competitions.append(CompetitionResponse(
                idcpt=comp.idcpt,
                name=comp.name,
                date=comp.date,
                nageurs=nageurs
            ))
        
        return SaisonResponse(
            saison=saison.saison,
            competitions=competitions
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching season: {str(e)}")


@router.get("/swims/list", response_model=List[NageNameResponse])
async def list_swims():
    """List all available swim types.
    
    Returns:
        List of all swim type names
    """
    try:
        results = ItemsName()
        results.appendlist(COTATION_MESSIEURS.values())
        results.appendlist(COTATION_DAMES.values())
        
        swims = []
        for item in results:
            swims.append(NageNameResponse(name=item.name))
        
        return swims
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing swims: {str(e)}")


@router.post("/ratings/calculate")
async def calculate_ratings(
    performances: List[CotationRequest],
    master: bool = Query(False, description="Use master coefficients"),
    cotation: Cotation = Depends(get_cotation)
):
    """Calculate performance ratings.
    
    Args:
        performances: List of swimmer performances to rate
        master: Whether to use master coefficients (default: False)
        
    Returns:
        List of performances with calculated ratings
    """
    try:
        results = []
        
        for perf in performances:
            # Create Nageur object
            nageur = Nageur(
                iuf=perf.iuf,
                name=perf.nageur,
                sexe=perf.sexe,
                yearofbirth=perf.annee,
                age=perf.age
            )
            
            # Add nage and calculate cotation
            nageur.addnage(
                nage=perf.nage,
                temps=perf.temps,
                bassin=perf.bassin
            )
            
            # Calculate cotation
            coeff_enable = master
            nageur.cotation(cotation=cotation, coeff_enable=coeff_enable)
            
            # Get the calculated points
            result = {
                "nageur": perf.nageur,
                "iuf": perf.iuf,
                "sexe": perf.sexe,
                "age": perf.age,
                "bassin": perf.bassin,
                "nage": perf.nage,
                "temps": perf.temps,
                "points": nageur.nages[0].points if len(nageur.nages) > 0 else None
            }
            results.append(result)
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating ratings: {str(e)}")
