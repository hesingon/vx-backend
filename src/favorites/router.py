from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.database.config import get_db
from src.favorites.schemas import FavoriteResponse, FavoriteWithListingResponse
from src.favorites.service import FavoriteService

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.post("", response_model=FavoriteResponse, status_code=201)
async def add_favorite(
    user_id: str = Query(..., description="User ID"),
    listing_id: str = Query(..., description="Listing ID"),
    db: AsyncSession = Depends(get_db),
):
    """Add a listing to user's favorites."""
    service = FavoriteService(db)
    favorite = await service.add_favorite(user_id, listing_id)
    return favorite


@router.delete("")
async def remove_favorite(
    user_id: str = Query(..., description="User ID"),
    listing_id: str = Query(..., description="Listing ID"),
    db: AsyncSession = Depends(get_db),
):
    """Remove a listing from user's favorites."""
    service = FavoriteService(db)
    success = await service.remove_favorite(user_id, listing_id)

    if not success:
        raise HTTPException(status_code=404, detail="Favorite not found")

    return {"message": "Favorite removed successfully"}


@router.get("", response_model=List[FavoriteWithListingResponse])
async def get_user_favorites(
    user_id: str = Query(..., description="User ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get all favorites for a user."""
    service = FavoriteService(db)
    favorites = await service.get_user_favorites(user_id)
    return favorites


@router.get("/check")
async def check_favorite(
    user_id: str = Query(..., description="User ID"),
    listing_id: str = Query(..., description="Listing ID"),
    db: AsyncSession = Depends(get_db),
):
    """Check if a listing is favorited by a user."""
    service = FavoriteService(db)
    is_favorited = await service.is_favorited(user_id, listing_id)
    return {"is_favorited": is_favorited}



