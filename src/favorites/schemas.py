from pydantic import BaseModel, ConfigDict
from datetime import datetime
from src.listings.schemas import ListingResponse


class FavoriteBase(BaseModel):
    user_id: str
    listing_id: str


class FavoriteCreate(FavoriteBase):
    pass


class FavoriteResponse(BaseModel):
    id: str
    user_id: str
    listing_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FavoriteWithListingResponse(BaseModel):
    id: str
    user_id: str
    listing_id: str
    created_at: datetime
    listing: ListingResponse

    model_config = ConfigDict(from_attributes=True)



