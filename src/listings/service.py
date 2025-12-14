from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from typing import List, Optional, Tuple
from fastapi import HTTPException

from src.database.models import Listing, Photo, Favorite
from src.listings.schemas import ListingCreate, ListingUpdate, ListingFilter, PhotoCreate


class ListingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_listing(self, listing_data: ListingCreate) -> Listing:
        """Create a new listing with photos."""
        from sqlalchemy.orm import selectinload
        
        # Create listing
        listing = Listing(
            house_type=listing_data.house_type,
            unit_type=listing_data.unit_type,
            region=listing_data.region,
            nearest_mrt=listing_data.nearest_mrt,
            postal_code=listing_data.postal_code,
            title=listing_data.title,
            description=listing_data.description,
            monthly_rent=listing_data.monthly_rent,
            poster_id=listing_data.poster_id,
            latitude=listing_data.latitude,
            longitude=listing_data.longitude,
        )
        self.db.add(listing)
        await self.db.flush()

        # Add photos if provided
        if listing_data.photos:
            for photo_data in listing_data.photos:
                photo = Photo(
                    listing_id=listing.id,
                    url=photo_data.url,
                    order=photo_data.order,
                )
                self.db.add(photo)

        await self.db.commit()
        
        # Refresh with photos loaded
        query = select(Listing).where(Listing.id == listing.id).options(selectinload(Listing.photos))
        result = await self.db.execute(query)
        listing = result.scalar_one()
        
        return listing

    async def get_listing(self, listing_id: str, user_id: Optional[str] = None) -> Optional[Listing]:
        """Get a single listing by ID."""
        query = select(Listing).where(Listing.id == listing_id)
        result = await self.db.execute(query)
        listing = result.scalar_one_or_none()

        if listing and user_id:
            # Check if user has favorited this listing
            favorite_query = select(Favorite).where(
                and_(Favorite.user_id == user_id, Favorite.listing_id == listing_id)
            )
            favorite_result = await self.db.execute(favorite_query)
            listing.is_favorite = favorite_result.scalar_one_or_none() is not None

        return listing

    async def get_listings(
        self, filters: ListingFilter, user_id: Optional[str] = None
    ) -> Tuple[List[Listing], int]:
        """Get listings with filters and pagination."""
        from sqlalchemy.orm import selectinload
        
        # Build base query with photos loaded
        query = select(Listing).options(selectinload(Listing.photos))

        # Apply filters
        conditions = []

        if filters.house_types:
            conditions.append(Listing.house_type.in_(filters.house_types))

        if filters.unit_types:
            conditions.append(Listing.unit_type.in_(filters.unit_types))

        if filters.regions:
            conditions.append(Listing.region.in_(filters.regions))

        if filters.min_rent is not None:
            conditions.append(Listing.monthly_rent >= filters.min_rent)

        if filters.max_rent is not None:
            conditions.append(Listing.monthly_rent <= filters.max_rent)

        if filters.nearest_mrt:
            conditions.append(Listing.nearest_mrt.ilike(f"%{filters.nearest_mrt}%"))

        if filters.postal_code:
            conditions.append(Listing.postal_code == filters.postal_code)

        if filters.search:
            search_term = f"%{filters.search}%"
            conditions.append(
                or_(
                    Listing.title.ilike(search_term),
                    Listing.description.ilike(search_term),
                )
            )

        if conditions:
            query = query.where(and_(*conditions))

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        # Apply sorting
        if filters.sort_by == "monthly_rent":
            order_column = Listing.monthly_rent
        else:
            order_column = Listing.created_at

        if filters.sort_order == "asc":
            query = query.order_by(order_column.asc())
        else:
            query = query.order_by(order_column.desc())

        # Apply pagination
        query = query.offset(filters.skip).limit(filters.limit)

        # Execute query
        result = await self.db.execute(query)
        listings = result.scalars().all()

        # If user_id provided, check favorites
        if user_id and listings:
            listing_ids = [listing.id for listing in listings]
            favorite_query = select(Favorite.listing_id).where(
                and_(Favorite.user_id == user_id, Favorite.listing_id.in_(listing_ids))
            )
            favorite_result = await self.db.execute(favorite_query)
            favorited_ids = set(favorite_result.scalars().all())

            for listing in listings:
                listing.is_favorite = listing.id in favorited_ids

        return listings, total

    async def update_listing(
        self, listing_id: str, listing_data: ListingUpdate, user_id: str
    ) -> Optional[Listing]:
        """Update a listing. Only the poster can update."""
        listing = await self.get_listing(listing_id)
        if not listing:
            return None

        # Check if user is the poster
        if listing.poster_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to update this listing")

        # Update fields
        update_data = listing_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(listing, field, value)

        await self.db.commit()
        await self.db.refresh(listing)
        return listing

    async def delete_listing(self, listing_id: str, user_id: str) -> bool:
        """Delete a listing. Only the poster can delete."""
        listing = await self.get_listing(listing_id)
        if not listing:
            return False

        # Check if user is the poster
        if listing.poster_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this listing")

        await self.db.delete(listing)
        await self.db.commit()
        return True

    async def add_photos(self, listing_id: str, photos: List[PhotoCreate]) -> List[Photo]:
        """Add photos to a listing."""
        listing = await self.get_listing(listing_id)
        if not listing:
            raise HTTPException(status_code=404, detail="Listing not found")

        photo_objects = []
        for photo_data in photos:
            photo = Photo(
                listing_id=listing_id,
                url=photo_data.url,
                order=photo_data.order,
            )
            self.db.add(photo)
            photo_objects.append(photo)

        await self.db.commit()
        for photo in photo_objects:
            await self.db.refresh(photo)

        return photo_objects

    async def delete_photo(self, photo_id: str, user_id: str) -> bool:
        """Delete a photo. Only the listing poster can delete."""
        query = select(Photo).where(Photo.id == photo_id)
        result = await self.db.execute(query)
        photo = result.scalar_one_or_none()

        if not photo:
            return False

        # Get listing to check ownership
        listing = await self.get_listing(photo.listing_id)
        if listing.poster_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this photo")

        await self.db.delete(photo)
        await self.db.commit()
        return True

