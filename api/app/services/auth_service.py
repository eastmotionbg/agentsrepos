"""Auth service — JWT, API keys, password hashing."""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User, ApiKey
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


def generate_api_key() -> str:
    """Generate a random API key: ar_live_<64 hex chars>."""
    return f"ar_live_{secrets.token_hex(32)}"


def hash_api_key(key: str) -> str:
    """Hash an API key for storage."""
    return hashlib.sha256(key.encode()).hexdigest()


def create_jwt_token(user_id: int) -> str:
    """Create a JWT access token."""
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def verify_jwt_token(token: str) -> Optional[int]:
    """Verify JWT and return user_id."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return int(payload.get("sub"))
    except (JWTError, ValueError, TypeError):
        return None


async def get_user_by_api_key(db: AsyncSession, api_key: str) -> Optional[User]:
    """Authenticate user by API key."""
    key_hash = hash_api_key(api_key)
    result = await db.execute(
        select(ApiKey).where(ApiKey.key_hash == key_hash)
    )
    api_key_record = result.scalar_one_or_none()
    if not api_key_record:
        return None
    
    # Update last_used
    api_key_record.last_used = datetime.now(timezone.utc)
    
    # Get user
    result = await db.execute(
        select(User).where(User.id == api_key_record.user_id)
    )
    return result.scalar_one_or_none()


async def get_user_by_token(db: AsyncSession, token: str) -> Optional[User]:
    """Authenticate user by JWT token."""
    user_id = verify_jwt_token(token)
    if not user_id:
        return None
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_api_key_for_user(
    db: AsyncSession, user: User, name: str, scopes: list[str]
) -> tuple[str, ApiKey]:
    """Create a new API key. Returns (raw_key, record)."""
    raw_key = generate_api_key()
    record = ApiKey(
        user_id=user.id,
        key_hash=hash_api_key(raw_key),
        name=name,
        scopes=scopes,
    )
    db.add(record)
    await db.flush()
    return raw_key, record
