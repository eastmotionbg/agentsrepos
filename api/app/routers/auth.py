"""Auth routes — register, login, API key management."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User
from app.schemas import (
    UserRegister, UserLogin, UserResponse,
    ApiKeyResponse, ApiResponse,
)
from app.services.auth_service import (
    hash_password, verify_password, generate_api_key,
    create_jwt_token, create_api_key_for_user,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=ApiResponse, status_code=201)
async def register(body: UserRegister, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    # Check if username exists
    existing = await db.execute(select(User).where(User.username == body.username))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Username already taken")
    
    # Check email
    if body.email:
        existing = await db.execute(select(User).where(User.email == body.email))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Email already registered")
    
    # Create user
    api_key = generate_api_key()
    import hashlib
    user = User(
        username=body.username,
        email=body.email,
        password_hash=hash_password(body.password),
        api_key=hashlib.sha256(api_key.encode()).hexdigest(),
    )
    db.add(user)
    await db.flush()
    
    token = create_jwt_token(user.id)
    return ApiResponse(data={
        "user": UserResponse.model_validate(user).model_dump(),
        "token": token,
        "api_key": api_key,  # only shown once
    })


@router.post("/login", response_model=ApiResponse)
async def login(body: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login with username/email + password."""
    query = select(User).where(
        (User.username == body.username) | (User.email == body.username)
    )
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user.id)
    return ApiResponse(data={
        "user": UserResponse.model_validate(user).model_dump(),
        "token": token,
    })


@router.post("/apikey", response_model=ApiKeyResponse)
async def create_api_key(
    request: Request,
    name: str = "default",
    scopes: str = "read,write,publish",
    db: AsyncSession = Depends(get_db),
):
    """Create a new API key. Requires JWT auth."""
    from app.services.auth_service import get_user_by_token
    
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="JWT token required")
    
    token = auth[7:]
    user = await get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    scope_list = scopes.split(",")
    raw_key, record = await create_api_key_for_user(db, user, name, scope_list)
    return ApiKeyResponse(api_key=raw_key, name=name, scopes=scope_list)
