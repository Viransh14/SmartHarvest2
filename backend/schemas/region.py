"""Request/response models for regions and shared analysis inputs."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class CustomRegion(BaseModel):
    """A user-drawn AOI as a bbox [west, south, east, north]."""
    name: str = Field(default="Custom AOI")
    bbox: list[float] = Field(..., min_length=4, max_length=4)


class AnalysisRequest(BaseModel):
    """Common body for classify / stress / advisory endpoints."""
    region_id: Optional[str] = Field(
        default=None, description="Preset region id (e.g. 'bhakra')."
    )
    bbox: Optional[list[float]] = Field(
        default=None, description="Custom AOI bbox; overrides region_id if given."
    )
    season: str = Field(default="kharif_2024")
    date: Optional[str] = Field(default=None, description="ISO date for the analysis window.")
    stage: Optional[str] = Field(default=None, description="Growth stage override.")
