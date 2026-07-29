"""User routes."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, Agent
from app.schemas import UserResponse, AgentResponse, ApiResponse

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/{username}", response_model=ApiResponse)
async def get_user_profile(username: str, db: AsyncSession = Depends(get_db)):
    """Get public user profile."""
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get their public agents
    agents_result = await db.execute(
        select(Agent).where(Agent.user_id == user.id, Agent.visibility == "public")
        .order_by(Agent.stars.desc())
    )
    agents = agents_result.scalars().all()
    
    return ApiResponse(data={
        "user": UserResponse.model_validate(user).model_dump(),
        "agents": [AgentResponse.model_validate(a).model_dump() for a in agents],
    })
