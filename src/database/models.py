from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey, DateTime, Enum as SQLEnum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
import uuid

from src.database.config import Base


def generate_uuid():
    return str(uuid.uuid4())


class HouseType(str, enum.Enum):
    LANDED = "Landed"
    APARTMENT = "Apartment"
    CONDO = "Condo"
    HDB = "HDB"
    COMMERCIAL = "Commercial"
    OFFICE = "Office"


class UnitType(str, enum.Enum):
    WHOLE = "Whole Unit"
    PARTIAL = "Partial"


class Region(str, enum.Enum):
    NORTH = "North"
    SOUTH = "South"
    EAST = "East"
    WEST = "West"
    CENTRAL = "Central"


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    wechat_openid = Column(String, unique=True, nullable=True, index=True)
    name = Column(String, nullable=False)
    avatar_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    listings = relationship("Listing", back_populates="poster_user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")


class Listing(Base):
    __tablename__ = "listings"

    id = Column(String, primary_key=True, default=generate_uuid)
    house_type = Column(SQLEnum(HouseType), nullable=False)
    unit_type = Column(SQLEnum(UnitType), nullable=False)
    region = Column(SQLEnum(Region), nullable=False)
    nearest_mrt = Column(String, nullable=False)
    postal_code = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    monthly_rent = Column(Float, nullable=False)
    poster_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    poster_user = relationship("User", back_populates="listings")
    photos = relationship("Photo", back_populates="listing", cascade="all, delete-orphan", order_by="Photo.order")
    favorites = relationship("Favorite", back_populates="listing", cascade="all, delete-orphan")

    # Indexes for common queries
    __table_args__ = (
        Index('idx_listing_region_house_type', 'region', 'house_type'),
        Index('idx_listing_monthly_rent', 'monthly_rent'),
        Index('idx_listing_created_at', 'created_at'),
    )


class Photo(Base):
    __tablename__ = "photos"

    id = Column(String, primary_key=True, default=generate_uuid)
    listing_id = Column(String, ForeignKey("listings.id", ondelete="CASCADE"), nullable=False)
    url = Column(String, nullable=False)
    order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    listing = relationship("Listing", back_populates="photos")

    __table_args__ = (
        Index('idx_photo_listing_id', 'listing_id'),
    )


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    listing_id = Column(String, ForeignKey("listings.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="favorites")
    listing = relationship("Listing", back_populates="favorites")

    __table_args__ = (
        Index('idx_favorite_user_id', 'user_id'),
        Index('idx_favorite_listing_id', 'listing_id'),
        Index('idx_favorite_user_listing', 'user_id', 'listing_id', unique=True),
    )



