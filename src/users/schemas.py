from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    name: str
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    wechat_openid: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    avatar_url: Optional[str] = None


class UserResponse(UserBase):
    id: str
    wechat_openid: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WeChatLoginRequest(BaseModel):
    code: str


class WeChatLoginResponse(BaseModel):
    user: UserResponse
    session_key: str  # In production, return JWT token instead



