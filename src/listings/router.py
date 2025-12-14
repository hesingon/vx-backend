from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.database.config import get_db
from src.listings.schemas import (
    ListingCreate,
    ListingUpdate,
    ListingResponse,
    ListingListResponse,
    ListingFilter,
    PhotoCreate,
    PhotoResponse,
    HouseType,
    UnitType,
    Region,
)
from src.listings.service import ListingService

router = APIRouter(prefix="/listings", tags=["listings"])


@router.post("", response_model=ListingResponse, status_code=201)
async def create_listing(
    listing_data: ListingCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new listing."""
    service = ListingService(db)
    listing = await service.create_listing(listing_data)
    return listing


@router.get("", response_model=ListingListResponse)
async def get_listings(
    house_types: Optional[List[HouseType]] = Query(None),
    unit_types: Optional[List[UnitType]] = Query(None),
    regions: Optional[List[Region]] = Query(None),
    min_rent: Optional[float] = Query(None, ge=0),
    max_rent: Optional[float] = Query(None, ge=0),
    nearest_mrt: Optional[str] = Query(None),
    postal_code: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    sort_by: Optional[str] = Query("created_at"),
    sort_order: Optional[str] = Query("desc"),
    user_id: Optional[str] = Query(None),  # For checking favorites
    db: AsyncSession = Depends(get_db),
):
    """
    Get all listings with optional filters.
    
    Filters:
    - house_types: Filter by house types (can specify multiple)
    - unit_types: Filter by unit types (can specify multiple)
    - regions: Filter by regions (can specify multiple)
    - min_rent: Minimum monthly rent
    - max_rent: Maximum monthly rent
    - nearest_mrt: Filter by MRT station (partial match)
    - postal_code: Filter by exact postal code
    - search: Search in title and description
    - skip: Number of records to skip (pagination)
    - limit: Maximum number of records to return
    - sort_by: Field to sort by (created_at, monthly_rent)
    - sort_order: Sort order (asc, desc)
    - user_id: User ID to check favorites (optional)
    """
    filters = ListingFilter(
        house_types=house_types,
        unit_types=unit_types,
        regions=regions,
        min_rent=min_rent,
        max_rent=max_rent,
        nearest_mrt=nearest_mrt,
        postal_code=postal_code,
        search=search,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    service = ListingService(db)
    listings, total = await service.get_listings(filters, user_id)

    return ListingListResponse(total=total, listings=listings)


@router.get("/{listing_id}", response_model=ListingResponse)
async def get_listing(
    listing_id: str,
    user_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get a single listing by ID."""
    service = ListingService(db)
    listing = await service.get_listing(listing_id, user_id)

    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    return listing


@router.put("/{listing_id}", response_model=ListingResponse)
async def update_listing(
    listing_id: str,
    listing_data: ListingUpdate,
    user_id: str = Query(..., description="User ID of the requester"),
    db: AsyncSession = Depends(get_db),
):
    """Update a listing. Only the poster can update."""
    service = ListingService(db)
    listing = await service.update_listing(listing_id, listing_data, user_id)

    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    return listing


@router.delete("/{listing_id}", status_code=204)
async def delete_listing(
    listing_id: str,
    user_id: str = Query(..., description="User ID of the requester"),
    db: AsyncSession = Depends(get_db),
):
    """Delete a listing. Only the poster can delete."""
    service = ListingService(db)
    success = await service.delete_listing(listing_id, user_id)

    if not success:
        raise HTTPException(status_code=404, detail="Listing not found")

    return None


@router.post("/{listing_id}/photos", response_model=List[PhotoResponse], status_code=201)
async def add_photos(
    listing_id: str,
    photos: List[PhotoCreate],
    db: AsyncSession = Depends(get_db),
):
    """Add photos to a listing."""
    service = ListingService(db)
    photo_objects = await service.add_photos(listing_id, photos)
    return photo_objects


@router.delete("/photos/{photo_id}", status_code=204)
async def delete_photo(
    photo_id: str,
    user_id: str = Query(..., description="User ID of the requester"),
    db: AsyncSession = Depends(get_db),
):
    """Delete a photo. Only the listing poster can delete."""
    service = ListingService(db)
    success = await service.delete_photo(photo_id, user_id)

    if not success:
        raise HTTPException(status_code=404, detail="Photo not found")

    return None



