from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import httpx

from src.database.models import User
from src.users.schemas import UserCreate, UserUpdate
from src.config import get_settings

settings = get_settings()


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_user(self, user_data: UserCreate) -> User:
        """Create a new user."""
        user = User(
            name=user_data.name,
            wechat_openid=user_data.wechat_openid,
            avatar_url=user_data.avatar_url,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def get_user(self, user_id: str) -> Optional[User]:
        """Get a user by ID."""
        query = select(User).where(User.id == user_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_user_by_openid(self, openid: str) -> Optional[User]:
        """Get a user by WeChat OpenID."""
        query = select(User).where(User.wechat_openid == openid)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """Update a user."""
        user = await self.get_user(user_id)
        if not user:
            return None

        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete_user(self, user_id: str) -> bool:
        """Delete a user."""
        user = await self.get_user(user_id)
        if not user:
            return False

        await self.db.delete(user)
        await self.db.commit()
        return True

    async def wechat_login(self, code: str) -> tuple[Optional[User], Optional[str]]:
        """
        Login or register user via WeChat Mini Program code.
        
        Returns:
            tuple: (User object, session_key)
        """
        # Exchange code for openid and session_key
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    "https://api.weixin.qq.com/sns/jscode2session",
                    params={
                        "appid": settings.WECHAT_APP_ID,
                        "secret": settings.WECHAT_APP_SECRET,
                        "js_code": code,
                        "grant_type": "authorization_code",
                    },
                )
                data = response.json()

                if "errcode" in data:
                    return None, None

                openid = data.get("openid")
                session_key = data.get("session_key")

                if not openid:
                    return None, None

                # Check if user exists
                user = await self.get_user_by_openid(openid)

                # If user doesn't exist, create one
                if not user:
                    user = await self.create_user(
                        UserCreate(
                            name=f"User_{openid[:8]}",  # Default name
                            wechat_openid=openid,
                        )
                    )

                return user, session_key

            except Exception as e:
                print(f"WeChat login error: {e}")
                return None, None



