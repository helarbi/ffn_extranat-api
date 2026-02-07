# -*- coding: utf-8 -*-
"""Pydantic models for API responses."""

from typing import List, Optional
from pydantic import BaseModel, Field


class NageResponse(BaseModel):
    """Swim performance model."""
    name: str
    temps: str = Field(..., description="Time in format MM:SS.ms")
    classement: Optional[str] = Field(None, description="Ranking/position")
    points: Optional[str] = Field(None, description="Performance points")
    bassin: Optional[str] = Field(None, description="Pool length (25m or 50m)")
    date: Optional[str] = Field(None, description="Performance date")


class NageurResponse(BaseModel):
    """Swimmer model."""
    name: str
    iuf: str = Field(..., description="FFN unique identifier")
    sexe: str = Field(..., description="Gender: M or F")
    yearofbirth: Optional[str] = Field(None, description="Year of birth")
    age: Optional[str] = Field(None, description="Age")
    nationality: Optional[str] = Field(None, description="Nationality code")


class NageurSearchResponse(BaseModel):
    """Simplified swimmer model for search results."""
    name: str
    iuf: str = Field(..., description="FFN unique identifier")
    sexe: str = Field(..., description="Gender: M or F")


class NageurWithNagesResponse(NageurResponse):
    """Swimmer with performances."""
    nages: List[NageResponse] = Field(default_factory=list, description="List of swim performances")


class RegionResponse(BaseModel):
    """Region model."""
    idreg: str
    idstruct: str
    name: str


class DepartementResponse(BaseModel):
    """Department model."""
    iddep: str
    idstruct: str
    name: str
    region: Optional[RegionResponse] = None


class ClubResponse(BaseModel):
    """Club model."""
    idclub: str
    name: str
    departement: Optional[DepartementResponse] = None


class ClubSearchResponse(BaseModel):
    """Simplified club model for search results."""
    idclub: str
    name: str


class CompetitionResponse(BaseModel):
    """Competition model."""
    idcpt: str
    name: str
    date: str
    nageurs: List[NageurWithNagesResponse] = Field(default_factory=list)


class SaisonResponse(BaseModel):
    """Season model."""
    saison: str = Field(..., description="Season year")
    competitions: List[CompetitionResponse] = Field(default_factory=list)


class NageNameResponse(BaseModel):
    """Swim type name."""
    name: str


class CotationRequest(BaseModel):
    """Request model for cotation calculation."""
    nageur: str
    annee: str
    age: int
    iuf: str
    sexe: str
    bassin: str
    nage: str
    temps: str


class TeamSearchRequest(BaseModel):
    """Request model for team search."""
    nages: List[str] = Field(..., description="List of swim types needed")
    nageurs: List[dict] = Field(..., description="List of swimmers with their performances")
    sexe: Optional[str] = Field(None, description="Gender filter: M, F, or number of max men/women")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str = "1.0.0"
