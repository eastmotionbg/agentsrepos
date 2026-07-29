"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Any
from datetime import datetime


# ─── Auth ───
class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_-]+$")
    email: str
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    username: str  # username or email
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    plan: str
    agent_count: int
    storage_used: int
    created_at: datetime

    class Config:
        from_attributes = True


class ApiKeyResponse(BaseModel):
    api_key: str  # only shown once on creation
    name: str
    scopes: list[str]


# ─── Agent ───
class AgentManifest(BaseModel):
    """The agent manifest structure (from agent.yml/json)."""
    name: str
    version: str = "0.1.0"
    description: str = ""
    author: Optional[str] = None
    license: Optional[str] = "MIT"
    runtime: dict  # {type: ..., version: ...}
    model: Optional[dict] = None
    tools: Optional[list] = None
    memory: Optional[dict] = None
    personality: Optional[dict] = None
    config: Optional[dict] = None
    dependencies: Optional[list] = None
    tags: Optional[list[str]] = None


class AgentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    description: str = ""
    runtime: str  # openclaw|langchain|crewai|autogen|generic
    visibility: str = "public"
    tags: list[str] = []
    manifest: dict  # raw manifest (agent.yml parsed)


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    visibility: Optional[str] = None
    tags: Optional[list[str]] = None
    manifest: Optional[dict] = None


class AgentResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: str
    runtime: str
    version: str
    visibility: str
    tags: list[str]
    stars: int
    forks: int
    downloads: int
    manifest: dict
    storage_bytes: int
    parent_id: Optional[int] = None
    is_fork: bool = False
    fork_of: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    success: bool = True
    data: list[AgentResponse]
    meta: dict  # {page, per_page, total}


# ─── Version ───
class VersionCreate(BaseModel):
    version: str
    changelog: str = ""
    manifest: Optional[dict] = None


class VersionResponse(BaseModel):
    id: int
    version: str
    commit_hash: Optional[str]
    changelog: Optional[str]
    manifest: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Rating ───
class RatingCreate(BaseModel):
    score: int = Field(ge=1, le=5)
    review: str = ""


class RatingResponse(BaseModel):
    id: int
    score: int
    review: Optional[str]
    created_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True


# ─── Search ───
class SearchParams(BaseModel):
    q: str = ""
    runtime: Optional[str] = None
    tags: Optional[list[str]] = None
    sort: str = "stars"  # stars|downloads|newest|updated
    page: int = 1
    per_page: int = 20


class SearchResponse(BaseModel):
    success: bool = True
    data: list[AgentResponse]
    meta: dict


# ─── Categories ───
class CategoryResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    icon: Optional[str]
    agent_count: int = 0

    class Config:
        from_attributes = True


# ─── Runners ───
class RunnerInfo(BaseModel):
    type: str
    version: str
    capabilities: list[str]
    description: str


# ─── Standard API response ───
class ApiResponse(BaseModel):
    success: bool = True
    data: Optional[Any] = None
    meta: Optional[dict] = None


class ApiError(BaseModel):
    success: bool = False
    error: dict  # {code, message}
