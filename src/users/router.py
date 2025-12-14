from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.config import get_db
from src.users.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    WeChatLoginRequest,
    WeChatLoginResponse,
)
from src.users.service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/wechat-login", response_model=WeChatLoginResponse)
async def wechat_login(
    login_data: WeChatLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Login or register user via WeChat Mini Program.
    
    The frontend should call wx.login() to get the code and send it here.
    """
    service = UserService(db)
    user, session_key = await service.wechat_login(login_data.code)

    if not user:
        raise HTTPException(status_code=400, detail="WeChat login failed")

    return WeChatLoginResponse(user=user, session_key=session_key)


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new user (for testing purposes)."""
    service = UserService(db)
    user = await service.create_user(user_data)
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a user by ID."""
    service = UserService(db)
    user = await service.get_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a user."""
    service = UserService(db)
    user = await service.update_user(user_id, user_data)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a user."""
    service = UserService(db)
    success = await service.delete_user(user_id)

    if not success:
        raise HTTPException(status_code=404, detail="User not found")

    return None



