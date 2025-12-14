from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class HouseType(str, Enum):
    LANDED = "Landed"
    APARTMENT = "Apartment"
    CONDO = "Condo"
    HDB = "HDB"
    COMMERCIAL = "Commercial"
    OFFICE = "Office"


class UnitType(str, Enum):
    WHOLE = "Whole Unit"
    PARTIAL = "Partial"


class Region(str, Enum):
    NORTH = "North"
    SOUTH = "South"
    EAST = "East"
    WEST = "West"
    CENTRAL = "Central"


# Photo Schemas
class PhotoBase(BaseModel):
    url: str
    order: int = 0


class PhotoCreate(PhotoBase):
    pass


class PhotoResponse(PhotoBase):
    id: str
    listing_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Listing Schemas
class ListingBase(BaseModel):
    house_type: HouseType
    unit_type: UnitType
    region: Region
    nearest_mrt: str
    postal_code: str
    title: str
    description: Optional[str] = None
    monthly_rent: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class ListingCreate(ListingBase):
    poster_id: str
    photos: Optional[List[PhotoCreate]] = []


class ListingUpdate(BaseModel):
    house_type: Optional[HouseType] = None
    unit_type: Optional[UnitType] = None
    region: Optional[Region] = None
    nearest_mrt: Optional[str] = None
    postal_code: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    monthly_rent: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class ListingResponse(ListingBase):
    id: str
    poster_id: str
    photos: List[PhotoResponse] = []
    created_at: datetime
    updated_at: datetime
    is_favorite: bool = False  # Will be set dynamically based on user

    model_config = ConfigDict(from_attributes=True)


class ListingListResponse(BaseModel):
    total: int
    listings: List[ListingResponse]


# Filter Schemas
class ListingFilter(BaseModel):
    house_types: Optional[List[HouseType]] = None
    unit_types: Optional[List[UnitType]] = None
    regions: Optional[List[Region]] = None
    min_rent: Optional[float] = None
    max_rent: Optional[float] = None
    nearest_mrt: Optional[str] = None
    postal_code: Optional[str] = None
    search: Optional[str] = None  # Search in title and description
    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=100)
    sort_by: Optional[str] = "created_at"  # created_at, monthly_rent
    sort_order: Optional[str] = "desc"  # asc, desc



