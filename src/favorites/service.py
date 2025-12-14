from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
from fastapi import HTTPException

from src.database.models import Favorite, Listing


class FavoriteService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_favorite(self, user_id: str, listing_id: str) -> Favorite:
        """Add a listing to user's favorites."""
        # Check if listing exists
        listing_query = select(Listing).where(Listing.id == listing_id)
        listing_result = await self.db.execute(listing_query)
        listing = listing_result.scalar_one_or_none()

        if not listing:
            raise HTTPException(status_code=404, detail="Listing not found")

        # Check if already favorited
        existing_query = select(Favorite).where(
            and_(Favorite.user_id == user_id, Favorite.listing_id == listing_id)
        )
        existing_result = await self.db.execute(existing_query)
        existing = existing_result.scalar_one_or_none()

        if existing:
            raise HTTPException(status_code=400, detail="Listing already in favorites")

        # Create favorite
        favorite = Favorite(user_id=user_id, listing_id=listing_id)
        self.db.add(favorite)
        await self.db.commit()
        await self.db.refresh(favorite)
        return favorite

    async def remove_favorite(self, user_id: str, listing_id: str) -> bool:
        """Remove a listing from user's favorites."""
        query = select(Favorite).where(
            and_(Favorite.user_id == user_id, Favorite.listing_id == listing_id)
        )
        result = await self.db.execute(query)
        favorite = result.scalar_one_or_none()

        if not favorite:
            return False

        await self.db.delete(favorite)
        await self.db.commit()
        return True

    async def get_user_favorites(self, user_id: str) -> List[Favorite]:
        """Get all favorites for a user with listing details."""
        query = select(Favorite).where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc())
        result = await self.db.execute(query)
        favorites = result.scalars().all()
        return favorites

    async def is_favorited(self, user_id: str, listing_id: str) -> bool:
        """Check if a listing is favorited by a user."""
        query = select(Favorite).where(
            and_(Favorite.user_id == user_id, Favorite.listing_id == listing_id)
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None



