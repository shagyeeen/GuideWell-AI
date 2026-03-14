"""
GuideWell AI - Groundwater API Routes
Endpoints for groundwater data access
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from app.models.schemas import (
    GroundwaterData, DistrictSummary, TrendResponse, 
    TrendData, Trend, LocationRequest
)
from app.services.groundwater_service import get_groundwater_service

router = APIRouter(prefix="/groundwater", tags=["Groundwater"])


@router.get("/", response_model=List[GroundwaterData])
async def get_all_groundwater_data(
    limit: int = Query(default=100, ge=1, le=500, description="Maximum number of records to return"),
    offset: int = Query(default=0, ge=0, description="Number of records to skip")
):
    """
    Get all groundwater data with pagination
    
    Returns a list of groundwater measurements from all monitored locations.
    """
    service = get_groundwater_service()
    all_data = service.get_all_data()
    return all_data[offset:offset + limit]


@router.get("/districts", response_model=List[str])
async def get_districts():
    """
    Get list of all available districts
    
    Returns a sorted list of districts that have groundwater data.
    """
    service = get_groundwater_service()
    return service.get_districts()


@router.get("/district/{district}", response_model=List[GroundwaterData])
async def get_district_data(district: str):
    """
    Get groundwater data for a specific district
    
    Args:
        district: Name of the district (case-insensitive)
    
    Returns all groundwater measurements for the specified district.
    """
    service = get_groundwater_service()
    data = service.get_by_district(district)
    
    if not data:
        raise HTTPException(
            status_code=404,
            detail=f"No groundwater data found for district: {district}"
        )
    
    return data


@router.get("/district/{district}/summary", response_model=DistrictSummary)
async def get_district_summary(district: str):
    """
    Get summary statistics for a district
    
    Args:
        district: Name of the district (case-insensitive)
    
    Returns aggregate statistics including average water level, 
    dominant quality, and status indicator.
    """
    service = get_groundwater_service()
    summary = service.get_district_summary(district)
    
    if not summary:
        raise HTTPException(
            status_code=404,
            detail=f"No groundwater data found for district: {district}"
        )
    
    return summary


@router.get("/search", response_model=List[GroundwaterData])
async def search_locations(
    q: str = Query(..., min_length=2, description="Search query")
):
    """
    Search for locations by name
    
    Args:
        q: Search query string (minimum 2 characters)
    
    Searches both district names and location names.
    """
    service = get_groundwater_service()
    results = service.search_locations(q)
    return results


@router.post("/by-coordinates", response_model=GroundwaterData)
async def get_by_coordinates(location: LocationRequest):
    """
    Get nearest groundwater data by coordinates
    
    Args:
        location: Latitude and longitude coordinates
    
    Returns groundwater data for the nearest monitored location.
    """
    service = get_groundwater_service()
    data = await service.get_nearest_location(location.latitude, location.longitude)
    
    if not data:
        raise HTTPException(
            status_code=404,
            detail="No groundwater data found near the specified coordinates"
        )
    
    return data


import random

@router.get("/trends/{district}", response_model=TrendResponse)
async def get_trends(
    district: str,
    location: Optional[str] = Query(None, description="Specific location within district")
):
    """
    Get historical trends for a district
    
    Args:
        district: Name of the district
        location: Optional specific location within the district
    
    Returns historical water level data and trend analysis.
    """
    service = get_groundwater_service()
    data = service.get_by_district(district)
    
    if not data:
        raise HTTPException(
            status_code=404,
            detail=f"No groundwater data found for district: {district}"
        )
    
    # Calculate district average for accurate representation
    avg_water_level = sum(d.water_level_mbgl for d in data) / len(data)
    scenario = data[0].scenario.value
    quality = data[0].quality.value
    
    # Generate historical trend data (simulated for demo)
    # Work backwards from 2025 to ensure the final value matches current data
    trends = []
    
    # Start from 2025 (current year) with actual average
    current_2025_level = round(avg_water_level, 2)
    
    # Generate historical data by working backwards
    historical_levels = [current_2025_level]
    temp_level = current_2025_level
    
    # Generate 2024 to 2018 (working backwards)
    for _ in range(7):  # 7 years back (2024, 2023, 2022, 2021, 2020, 2019, 2018)
        # Work backwards: each year was slightly better (lower water level)
        # Reverse the depletion trend
        decline_factor = random.uniform(0.02, 0.08)  # 2-8% improvement going back
        temp_level = temp_level / (1 + decline_factor)
        historical_levels.insert(0, round(temp_level, 2))
    
    # Now create the trend data from 2018 to 2025
    for i, year in enumerate(range(2018, 2026)):
        trends.append(TrendData(
            year=year,
            water_level=historical_levels[i],
            scenario=scenario if year >= 2022 else "Semi-Critical" if scenario in ["Critical", "Over-Exploited"] else "Safe",
            quality=quality
        ))
    
    # Determine overall trend
    if trends[-1].water_level > trends[0].water_level:
        overall_trend = Trend.DECLINING  # Higher value = deeper = worse
        recommendation = f"Water levels are declining (currently at {trends[-1].water_level} mbgl). Consider implementing rainwater harvesting and reducing borewell usage."
    elif trends[-1].water_level < trends[0].water_level:
        overall_trend = Trend.INCREASING  # Lower value = shallower = better
        recommendation = f"Water levels are improving (currently at {trends[-1].water_level} mbgl)! Continue conservation efforts."
    else:
        overall_trend = Trend.STABLE
        recommendation = f"Water levels are stable around {trends[-1].water_level} mbgl. Maintain current conservation practices."
    
    return TrendResponse(
        district=district,
        location=location,
        trends=trends,
        overall_trend=overall_trend,
        recommendation=recommendation
    )
