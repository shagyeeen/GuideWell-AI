"""
GuideWell AI - Pydantic Schemas
Data models for API requests and responses
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class WaterQuality(str, Enum):
    """Water quality levels"""
    GOOD = "Good"
    MODERATE = "Moderate"
    POOR = "Poor"


class WaterScenario(str, Enum):
    """Water availability scenarios"""
    SAFE = "Safe"
    SEMI_CRITICAL = "Semi-Critical"
    CRITICAL = "Critical"
    OVER_EXPLOITED = "Over-Exploited"


class Trend(str, Enum):
    """Water level trend"""
    STABLE = "Stable"
    DECLINING = "Declining"
    FLUCTUATING = "Fluctuating"
    INCREASING = "Increasing"


# ============== Request Schemas ==============

class LocationRequest(BaseModel):
    """Request with latitude and longitude"""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")


class ChatRequest(BaseModel):
    """Chat message request"""
    message: str = Field(..., min_length=1, max_length=1000, description="User's question")
    location: Optional[str] = Field(None, description="User's location context")
    district: Optional[str] = Field(None, description="District for context")


# ============== Response Schemas ==============

class GroundwaterStatus(BaseModel):
    """Status color indicator"""
    color: str = Field(..., description="Color code: green, yellow, red")
    label: str = Field(..., description="Status label")
    description: str = Field(..., description="Human-readable description")


class GroundwaterData(BaseModel):
    """Complete groundwater data for a location"""
    state: str = Field(..., description="State name")
    district: str = Field(..., description="District name")
    location: str = Field(..., description="Specific location/area")
    year: int = Field(..., description="Data year")
    water_level_mbgl: float = Field(..., description="Water level in meters below ground level")
    ph: Optional[float] = Field(None, description="pH level of water")
    quality: WaterQuality = Field(..., description="Water quality rating")
    scenario: WaterScenario = Field(..., description="Availability scenario")
    status: GroundwaterStatus = Field(..., description="Color-coded status")


class DistrictSummary(BaseModel):
    """Summary statistics for a district"""
    district: str
    total_locations: int
    avg_water_level: float
    min_water_level: float
    max_water_level: float
    avg_ph: Optional[float]
    dominant_scenario: WaterScenario
    dominant_quality: WaterQuality
    status: GroundwaterStatus


class TrendData(BaseModel):
    """Historical trend data point"""
    year: int
    water_level: float
    scenario: str
    quality: str


class TrendResponse(BaseModel):
    """Historical trends response"""
    district: str
    location: Optional[str]
    trends: List[TrendData]
    overall_trend: Trend
    recommendation: str


class ChatResponse(BaseModel):
    """AI chatbot response"""
    response: str = Field(..., description="AI-generated response")
    context_used: bool = Field(default=False, description="Whether location context was used")
    detected_location: Optional[str] = Field(None, description="The specific location detected/used")
    suggestions: List[str] = Field(default_factory=list, description="Follow-up suggestions")
    sources: List[str] = Field(default_factory=list, description="Data sources referenced")


class HealthCheck(BaseModel):
    """API health check response"""
    status: str = "healthy"
    version: str
    message: str


class LocationInfo(BaseModel):
    """Reverse geocoded location info"""
    district: str
    state: str
    country: str
    formatted: str
