"""API routes for agents."""
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import yaml

from app.database import get_db
from app.models import User, Agent, Rating
from app.schemas import (
    AgentCreate, AgentUpdate, AgentResponse, AgentListResponse,
    ApiResponse, SearchResponse
)
from app.services.agent_service import agent_service
from app.services.auth_service import get_user_by_api_key, get_user_by_token
from app.adapters import get_adapter, list_runtimes
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

router = APIRouter(tags=["agents"])

VALID_RUNTIMES = {"openclaw", "langchain", "crewai", "autogen", "generic"}


async def _get_current_user(request: Request, db: AsyncSession) -> User | None:
    """Extract user from Authorization header (JWT or API key)."""
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        token = auth[7:]
        if token.startswith("ar_live_"):
            return await get_user_by_api_key(db, token)
        return await get_user_by_token(db, token)
    return None


def _slug_from(username: str, name: str) -> str:
    return f"{username}/{name}"


# ─── Collection endpoints (no slug) ───

@router.get("/api/agents", response_model=AgentListResponse)
async def list_agents(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    runtime: Optional[str] = None,
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    sort: str = Query("newest", regex="^(newest|stars|downloads|updated)$"),
    db: AsyncSession = Depends(get_db),
):
    """List public agents."""
    tag_list = tags.split(",") if tags else None
    agents, total = await agent_service.list_agents(
        db, page=page, per_page=per_page, runtime=runtime, tags=tag_list, sort=sort
    )
    return AgentListResponse(
        data=[AgentResponse.model_validate(a) for a in agents],
        meta={"page": page, "per_page": per_page, "total": total}
    )


@router.get("/api/agents/search", response_model=SearchResponse)
async def search_agents(
    q: str = Query("", description="Search query"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search agents."""
    agents, total = await agent_service.search(db, q, page=page, per_page=per_page)
    return SearchResponse(
        data=[AgentResponse.model_validate(a) for a in agents],
        meta={"page": page, "per_page": per_page, "total": total}
    )


@router.get("/api/agents/runners", response_model=ApiResponse)
async def list_all_runners():
    """List supported runtimes."""
    return ApiResponse(data=list_runtimes())


@router.post("/api/agents", response_model=ApiResponse, status_code=201)
async def create_agent(
    body: AgentCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Publish a new agent."""
    user = await _get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    if body.runtime not in VALID_RUNTIMES:
        raise HTTPException(status_code=400, detail=f"Invalid runtime. Must be one of: {VALID_RUNTIMES}")
    
    adapter = get_adapter(body.runtime)
    if adapter:
        is_valid, errors = await adapter.validate(body.manifest)
        if not is_valid:
            raise HTTPException(status_code=400, detail={"code": "VALIDATION_ERROR", "errors": errors})
    
    try:
        agent = await agent_service.create_agent(db, user, body)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return ApiResponse(data=AgentResponse.model_validate(agent))


# ─── Agent-specific endpoints (username/name pattern) ───

@router.get("/api/agents/{username}/{agent_name}", response_model=ApiResponse)
async def get_agent(username: str, agent_name: str, db: AsyncSession = Depends(get_db)):
    """Get agent details."""
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": f"Agent '{slug}' not found"})
    resp = AgentResponse.model_validate(agent)
    # Add fork info
    if agent.parent_id:
        parent = await agent_service.get_agent_by_id(db, agent.parent_id)
        if parent:
            resp.is_fork = True
            resp.fork_of = parent.slug
    return ApiResponse(data=resp)


@router.get("/api/agents/{username}/{agent_name}/manifest", response_model=dict)
async def get_manifest(username: str, agent_name: str, format: str = "json", db: AsyncSession = Depends(get_db)):
    """Get agent manifest as JSON or YAML."""
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if format == "yaml":
        return {"yaml": yaml.dump(agent.manifest, default_flow_style=False)}
    return agent.manifest


@router.get("/api/agents/{username}/{agent_name}/download")
async def download_agent(username: str, agent_name: str, db: AsyncSession = Depends(get_db)):
    """Download agent repo as tar.gz."""
    from fastapi.responses import StreamingResponse
    import io
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    from app.services.git_service import git_service
    tar_bytes = git_service.archive(slug)
    
    agent.downloads = (agent.downloads or 0) + 1
    await db.flush()
    
    return StreamingResponse(
        io.BytesIO(tar_bytes),
        media_type="application/x-tar",
        headers={"Content-Disposition": f"attachment; filename={slug.replace('/', '_')}.tar"}
    )


@router.get("/api/agents/{username}/{agent_name}/versions", response_model=ApiResponse)
async def list_versions(username: str, agent_name: str, db: AsyncSession = Depends(get_db)):
    """List all versions of an agent."""
    from sqlalchemy import select
    from app.models import Version
    from app.schemas import VersionResponse
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    result = await db.execute(
        select(Version).where(Version.agent_id == agent.id).order_by(Version.created_at.desc())
    )
    versions = result.scalars().all()
    return ApiResponse(data=[VersionResponse.model_validate(v) for v in versions])


@router.post("/api/agents/{username}/{agent_name}/run", response_model=ApiResponse)
async def run_agent(
    username: str,
    agent_name: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Run an agent in a sandboxed Docker container."""
    body = {}
    try:
        body = await request.json()
    except Exception:
        pass
    
    message = body.get("message", "Hello!")
    timeout = min(body.get("timeout", 30), 60)
    enable_network = body.get("network", False)
    
    # User-provided LLM API keys (passed to sandbox safely)
    user_api_keys = body.get("api_keys", {})
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    from app.services.sandbox_service import sandbox_runner
    
    result = await sandbox_runner.run_agent(
        manifest=agent.manifest or {},
        message=message,
        runtime=agent.runtime,
        repo_slug=slug,
        timeout=timeout,
        enable_network=enable_network,
        user_api_keys=user_api_keys,
    )
    
    return ApiResponse(data=result)


@router.put("/api/agents/{username}/{agent_name}", response_model=ApiResponse)
async def update_agent(
    username: str,
    agent_name: str,
    body: AgentUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Update agent."""
    user = await _get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if agent.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your agent")
    
    agent = await agent_service.update_agent(db, agent, body)
    return ApiResponse(data=AgentResponse.model_validate(agent))


@router.delete("/api/agents/{username}/{agent_name}", response_model=ApiResponse)
async def delete_agent(
    username: str,
    agent_name: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Delete agent."""
    user = await _get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if agent.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your agent")
    
    await agent_service.delete_agent(db, agent)
    return ApiResponse(data={"deleted": True})


@router.post("/api/agents/{username}/{agent_name}/fork", response_model=ApiResponse)
async def fork_agent(
    username: str,
    agent_name: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Fork an agent."""
    user = await _get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    try:
        forked = await agent_service.fork_agent(db, user, agent)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return ApiResponse(data=AgentResponse.model_validate(forked))


@router.post("/api/agents/{username}/{agent_name}/star", response_model=ApiResponse)
async def star_agent(
    username: str,
    agent_name: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Toggle star on/off for an agent."""
    user = await _get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    from sqlalchemy import select, delete as sa_delete
    from app.models import Rating
    
    # Check if already starred (score=5 as star)
    existing = await db.execute(
        select(Rating).where(
            Rating.agent_id == agent.id,
            Rating.user_id == user.id,
            Rating.score == 5,
            Rating.review.is_(None)
        )
    )
    star = existing.scalar_one_or_none()
    
    if star:
        # Unstar
        await db.delete(star)
        agent.stars = max((agent.stars or 0) - 1, 0)
        await db.flush()
        return ApiResponse(data={"starred": False, "stars": agent.stars})
    else:
        # Star
        rating = Rating(agent_id=agent.id, user_id=user.id, score=5)
        db.add(rating)
        agent.stars = (agent.stars or 0) + 1
        await db.flush()
        return ApiResponse(data={"starred": True, "stars": agent.stars})


@router.post("/api/agents/{username}/{agent_name}/rate", response_model=ApiResponse)
async def rate_agent(
    username: str,
    agent_name: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Rate an agent (1-5 stars) with optional review."""
    user = await _get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    body = {}
    try:
        body = await request.json()
    except Exception:
        pass
    
    score = body.get("score")
    review = body.get("review", "")
    
    if not score or score < 1 or score > 5:
        raise HTTPException(status_code=400, detail="Score must be 1-5")
    
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    from sqlalchemy import select
    from app.models import Rating
    
    # Check existing rating (exclude stars)
    existing = await db.execute(
        select(Rating).where(
            Rating.agent_id == agent.id,
            Rating.user_id == user.id,
            Rating.review.is_not(None)
        )
    )
    old_rating = existing.scalar_one_or_none()
    
    if old_rating:
        # Update existing rating
        old_score = old_rating.score
        old_rating.score = score
        if review:
            old_rating.review = review
    else:
        # Create new rating
        rating = Rating(agent_id=agent.id, user_id=user.id, score=score, review=review or None)
        db.add(rating)
    
    await db.flush()
    
    # Compute average rating
    result = await db.execute(
        select(func.avg(Rating.score), func.count(Rating.id)).where(
            Rating.agent_id == agent.id,
            Rating.review.is_not(None)
        )
    )
    avg_score, count = result.first()
    
    return ApiResponse(data={
        "rated": True,
        "score": score,
        "average": round(float(avg_score), 2) if avg_score else None,
        "count": count or 0,
    })


@router.get("/api/agents/{username}/{agent_name}/ratings", response_model=ApiResponse)
async def get_ratings(
    username: str,
    agent_name: str,
    db: AsyncSession = Depends(get_db),
):
    """Get all ratings and reviews for an agent."""
    slug = _slug_from(username, agent_name)
    agent = await agent_service.get_agent(db, slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    from sqlalchemy import select
    from app.models import Rating
    from app.schemas import UserResponse
    
    result = await db.execute(
        select(Rating)
        .where(Rating.agent_id == agent.id, Rating.review.is_not(None))
        .order_by(Rating.created_at.desc())
        .options(selectinload(Rating.user))
    )
    ratings = result.scalars().all()
    
    avg = sum(r.score for r in ratings) / len(ratings) if ratings else 0
    
    return ApiResponse(data={
        "average": round(avg, 2),
        "count": len(ratings),
        "reviews": [{
            "id": r.id,
            "score": r.score,
            "review": r.review,
            "username": r.user.username if r.user else "anonymous",
            "created_at": str(r.created_at),
        } for r in ratings],
    })
