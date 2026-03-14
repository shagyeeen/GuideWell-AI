"""
GuideWell AI - Groundwater Data Service
Handles loading, processing, and querying groundwater data
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Optional, Dict, Any
from functools import lru_cache
import logging

from app.config import settings
from app.models.schemas import (
    GroundwaterData, GroundwaterStatus, DistrictSummary,
    TrendData, TrendResponse, WaterQuality, WaterScenario, Trend, LocationInfo
)

logger = logging.getLogger(__name__)


class GroundwaterService:
    """Service for managing groundwater data operations"""
    
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self._load_data()
    
    def _load_data(self) -> None:
        """Load groundwater data from CSV file"""
        try:
            csv_path = Path(settings.groundwater_csv)
            if csv_path.exists():
                self.df = pd.read_csv(csv_path)
                logger.info(f"Loaded {len(self.df)} records from {csv_path}")
            else:
                logger.warning(f"CSV file not found at {csv_path}, using sample data")
                self._create_sample_data()
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            self._create_sample_data()
    
    def _create_sample_data(self) -> None:
        """Create sample groundwater data"""
        self.df = pd.DataFrame({
            'State': ['Tamil Nadu'] * 20,
            'District': ['Coimbatore', 'Chennai', 'Madurai', 'Tiruchirappalli', 'Salem'] * 4,
            'Location': [
                'Sulur - Kalapatti', 'Adyar', 'Thiruparankundram', 'Srirangam', 'Fairlands',
                'Saravanampatti', 'T.Nagar', 'Anna Nagar', 'Woraiyur', 'Ammapet',
                'Ganapathy', 'Velachery', 'Ellis Nagar', 'Cantonment', 'Attur',
                'RS Puram', 'OMR', 'KK Nagar', 'Thillai Nagar', 'Hasthampatti'
            ],
            'Year': [2023] * 20,
            'WaterLevel_mbgl': [9.8, 14.2, 8.5, 10.2, 12.1, 11.2, 16.8, 7.4, 9.1, 15.3,
                               10.9, 18.5, 6.2, 11.8, 13.7, 8.2, 22.1, 5.8, 10.5, 14.9],
            'pH': [7.3, 6.8, 7.1, 7.0, 6.9, 7.2, 6.7, 7.4, 7.1, 6.8,
                   7.1, 6.5, 7.3, 7.0, 6.9, 7.2, 6.4, 7.5, 7.0, 6.8],
            'Quality': ['Good', 'Poor', 'Good', 'Good', 'Moderate'] * 4,
            'Scenario': ['Safe', 'Semi-Critical', 'Safe', 'Semi-Critical', 'Critical'] * 4
        })
    
    def _get_status(self, scenario: str) -> GroundwaterStatus:
        """Get color-coded status from scenario"""
        scenario_lower = scenario.lower().replace('-', '').replace('_', '').replace(' ', '')
        
        if scenario_lower in ['safe']:
            return GroundwaterStatus(
                color="green",
                label="Safe",
                description="Groundwater levels are healthy and sustainable"
            )
        elif scenario_lower in ['semicritical', 'semcritical']:
            return GroundwaterStatus(
                color="yellow", 
                label="Semi-Critical",
                description="Groundwater levels need monitoring and conservation"
            )
        elif scenario_lower in ['critical']:
            return GroundwaterStatus(
                color="orange",
                label="Critical",
                description="Groundwater is depleting - urgent conservation needed"
            )
        else:  # Over-Exploited
            return GroundwaterStatus(
                color="red",
                label="Over-Exploited",
                description="Severe groundwater depletion - immediate action required"
            )
    
    def get_all_data(self) -> List[GroundwaterData]:
        """Get all groundwater data"""
        if self.df is None:
            return []
        
        results = []
        for _, row in self.df.iterrows():
            try:
                data = self._row_to_groundwater_data(row)
                if data:
                    results.append(data)
            except Exception as e:
                logger.warning(f"Error processing row: {e}")
                continue
        
        return results
    
    def _row_to_groundwater_data(self, row: pd.Series) -> Optional[GroundwaterData]:
        """Convert a DataFrame row to GroundwaterData"""
        try:
            scenario_val = row.get('Scenario', 'Safe')
            quality_val = row.get('Quality', 'Good')
            
            # Normalize scenario and quality values
            scenario_map = {
                'safe': WaterScenario.SAFE,
                'semi-critical': WaterScenario.SEMI_CRITICAL,
                'semicritical': WaterScenario.SEMI_CRITICAL,
                'critical': WaterScenario.CRITICAL,
                'over-exploited': WaterScenario.OVER_EXPLOITED,
                'overexploited': WaterScenario.OVER_EXPLOITED,
            }
            
            quality_map = {
                'good': WaterQuality.GOOD,
                'moderate': WaterQuality.MODERATE,
                'poor': WaterQuality.POOR,
            }
            
            scenario = scenario_map.get(str(scenario_val).lower().strip(), WaterScenario.SAFE)
            quality = quality_map.get(str(quality_val).lower().strip(), WaterQuality.GOOD)
            
            return GroundwaterData(
                state=str(row.get('State', 'Tamil Nadu')),
                district=str(row.get('District', 'Unknown')),
                location=str(row.get('Location', 'Unknown')),
                year=int(row.get('Year', 2023)),
                water_level_mbgl=float(row.get('WaterLevel_mbgl', 0)),
                ph=float(row.get('pH', 7.0)) if pd.notna(row.get('pH')) else None,
                quality=quality,
                scenario=scenario,
                status=self._get_status(str(scenario_val))
            )
        except Exception as e:
            logger.error(f"Error converting row: {e}")
            return None
    
    def get_by_district(self, district: str) -> List[GroundwaterData]:
        """Get groundwater data for a specific district"""
        if self.df is None:
            return []
        
        filtered = self.df[self.df['District'].str.lower() == district.lower()]
        results = []
        
        for _, row in filtered.iterrows():
            data = self._row_to_groundwater_data(row)
            if data:
                results.append(data)
        
        return results
    
    def get_by_location(self, location: str) -> List[GroundwaterData]:
        """Get groundwater data for a specific location"""
        if self.df is None:
            return []
        
        # Fuzzy match on location
        location_lower = location.lower()
        filtered = self.df[self.df['Location'].str.lower().str.contains(location_lower, na=False)]
        
        results = []
        for _, row in filtered.iterrows():
            data = self._row_to_groundwater_data(row)
            if data:
                results.append(data)
        
        return results
    
    def get_district_summary(self, district: str) -> Optional[DistrictSummary]:
        """Get summary statistics for a district"""
        data = self.get_by_district(district)
        if not data:
            return None
        
        water_levels = [d.water_level_mbgl for d in data]
        ph_values = [d.ph for d in data if d.ph is not None]
        scenarios = [d.scenario for d in data]
        qualities = [d.quality for d in data]
        
        # Get dominant scenario and quality
        scenario_counts = {}
        for s in scenarios:
            scenario_counts[s] = scenario_counts.get(s, 0) + 1
        dominant_scenario = max(scenario_counts, key=scenario_counts.get)
        
        quality_counts = {}
        for q in qualities:
            quality_counts[q] = quality_counts.get(q, 0) + 1
        dominant_quality = max(quality_counts, key=quality_counts.get)
        
        return DistrictSummary(
            district=district,
            total_locations=len(data),
            avg_water_level=round(np.mean(water_levels), 2),
            min_water_level=round(min(water_levels), 2),
            max_water_level=round(max(water_levels), 2),
            avg_ph=round(np.mean(ph_values), 2) if ph_values else None,
            dominant_scenario=dominant_scenario,
            dominant_quality=dominant_quality,
            status=self._get_status(dominant_scenario.value)
        )
    
    def get_districts(self) -> List[str]:
        """Get list of all districts"""
        if self.df is None:
            return []
        return sorted(self.df['District'].dropna().unique().tolist())
    
    async def get_nearest_location(self, lat: float, lon: float) -> Optional[GroundwaterData]:
        """Get nearest location data using geocoding"""
        import asyncio
        
        def _reverse_geocode():
            try:
                from geopy.geocoders import Nominatim
                geolocator = Nominatim(user_agent="guidewell_ai")
                search_query = f"{lat}, {lon}"
                location = geolocator.reverse(search_query, timeout=5)
                return location
            except Exception as e:
                logger.warning(f"Reverse geocoding failed: {e}")
                return None

        location = await asyncio.to_thread(_reverse_geocode)
        
        if location and location.raw.get('address'):
            address = location.raw['address']
            # Find district/city from address
            detected_place = address.get('state_district') or address.get('county') or address.get('city') or address.get('town')
            
            if detected_place:
                districts = self.get_districts()
                detected_place_lower = detected_place.lower()
                for dist in districts:
                    if dist.lower() in detected_place_lower or detected_place_lower in dist.lower():
                        data = self.get_by_district(dist)
                        if data:
                            logger.info(f"Auto-detected location for {lat}, {lon}: {dist}")
                            return data[0]
        
        # Fallback to Coimbatore
        data = self.get_by_district("Coimbatore")
        return data[0] if data else None
    
    def search_locations(self, query: str) -> List[GroundwaterData]:
        """Search for locations matching query"""
        if self.df is None:
            return []
        
        query_lower = query.lower()
        
        # Search in District and Location columns
        mask = (
            self.df['District'].str.lower().str.contains(query_lower, na=False) |
            self.df['Location'].str.lower().str.contains(query_lower, na=False)
        )
        
        filtered = self.df[mask]
        results = []
        
        for _, row in filtered.head(10).iterrows():  # Limit to 10 results
            data = self._row_to_groundwater_data(row)
            if data:
                results.append(data)
        
        return results
    
    def find_nearest_known_location(self, place_name: str) -> Dict[str, Any]:
        """
        Find the nearest known location when the requested place isn't in database.
        Returns dict with 'found', 'is_exact', 'location_data', 'message', 'nearby_place'
        """
        if self.df is None:
            return {"found": False, "message": "No data available"}
        
        place_lower = place_name.lower().strip()
        
        # Step 1: Try exact match in District
        district_match = self.df[self.df['District'].str.lower() == place_lower]
        if not district_match.empty:
            data = self._row_to_groundwater_data(district_match.iloc[0])
            return {
                "found": True,
                "is_exact": True,
                "location_data": data,
                "district": district_match.iloc[0]['District'],
                "message": None
            }
        
        # Step 2: Try exact match in Location
        location_match = self.df[self.df['Location'].str.lower() == place_lower]
        if not location_match.empty:
            data = self._row_to_groundwater_data(location_match.iloc[0])
            return {
                "found": True,
                "is_exact": True,
                "location_data": data,
                "district": location_match.iloc[0]['District'],
                "message": None
            }
        
        # Step 3: Try partial match in Location
        partial_match = self.df[self.df['Location'].str.lower().str.contains(place_lower, na=False)]
        if not partial_match.empty:
            data = self._row_to_groundwater_data(partial_match.iloc[0])
            return {
                "found": True,
                "is_exact": True,
                "location_data": data,
                "district": partial_match.iloc[0]['District'],
                "message": None
            }
        
        # Step 4: Try partial match in District
        partial_district = self.df[self.df['District'].str.lower().str.contains(place_lower, na=False)]
        if not partial_district.empty:
            data = self._row_to_groundwater_data(partial_district.iloc[0])
            return {
                "found": True,
                "is_exact": True,
                "location_data": data,
                "district": partial_district.iloc[0]['District'],
                "message": None
            }
        
        # Step 5: Curated Fallback - match common areas to nearest major districts
        tn_district_neighbors = {
            "chennai": ["Chennai", "Chengalpattu", "Kancheepuram"],
            "coimbatore": ["Coimbatore", "Tiruppur", "Erode", "Nilgiris"],
            "madurai": ["Madurai", "Theni", "Dindigul", "Sivaganga"],
            "trichy": ["Tiruchirappalli", "Thanjavur", "Pudukkottai", "Karur"],
            "salem": ["Salem", "Namakkal", "Dharmapuri", "Krishnagiri"],
            "tirunelveli": ["Tirunelveli", "Tenkasi", "Thoothukudi", "Kanyakumari"],
            "vellore": ["Vellore", "Ranipet", "Tirupathur", "Tiruvannamalai"],
            "erode": ["Erode", "Tiruppur", "Coimbatore", "Namakkal"],
        }
        
        # Try fuzzy match with regions
        for region, districts in tn_district_neighbors.items():
            if region in place_lower or place_lower in region:
                for dist in districts:
                    data = self.get_by_district(dist)
                    if data:
                        return {
                            "found": True,
                            "is_exact": False,
                            "location_data": data[0],
                            "district": dist,
                            "nearby_place": data[0].location,
                            "message": f"Area not in records. Showing nearest district: {dist}"
                        }
        
        # Final fallback: return Coimbatore (central TN)
        fallback_data = self.get_by_district("Coimbatore")
        if fallback_data:
            return {
                "found": True,
                "is_exact": False,
                "location_data": fallback_data[0],
                "district": "Coimbatore",
                "nearby_place": fallback_data[0].location,
                "message": "Area not in records. Showing reference data for Coimbatore"
            }
        
        return {"found": False, "message": f"No data available for '{place_name}'"}


# Singleton instance
_groundwater_service: Optional[GroundwaterService] = None


def get_groundwater_service() -> GroundwaterService:
    """Get or create groundwater service instance"""
    global _groundwater_service
    if _groundwater_service is None:
        _groundwater_service = GroundwaterService()
    return _groundwater_service
