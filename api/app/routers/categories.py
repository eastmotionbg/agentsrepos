"""Categories routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models import Category, Agent
from app.schemas import CategoryResponse, ApiResponse

router = APIRouter(prefix="/api/categories", tags=["categories"])

# Default categories seeded on first run
DEFAULT_CATEGORIES = [
    ("Productivity", "productivity", "📝", "Agents for productivity and automation"),
    ("Coding", "coding", "💻", "Code generation, review, debugging"),
    ("Research", "research", "🔬", "Research and analysis agents"),
    ("Creative", "creative", "🎨", "Writing, art, music, creative tasks"),
    ("Data", "data", "📊", "Data analysis, ETL, visualization"),
    ("Customer Support", "support", "🎧", "Customer service and support"),
    ("DevOps", "devops", "⚙️", "Infrastructure, deployment, monitoring"),
    ("Finance", "finance", "💰", "Trading, accounting, financial analysis"),
    ("Education", "education", "📚", "Tutoring, courses, learning"),
    ("Entertainment", "entertainment", "🎮", "Games, fun, entertainment"),
]


@router.get("", response_model=ApiResponse)
async def list_categories(db: AsyncSession = Depends(get_db)):
    """List all categories with agent counts."""
    result = await db.execute(select(Category).order_by(Category.sort_order))
    categories = result.scalars().all()
    
    if not categories:
        # Seed defaults
        for i, (name, slug, icon, desc) in enumerate(DEFAULT_CATEGORIES):
            db.add(Category(name=name, slug=slug, icon=icon, description=desc, sort_order=i))
        await db.flush()
        result = await db.execute(select(Category).order_by(Category.sort_order))
        categories = result.scalars().all()
    
    return ApiResponse(data=[
        CategoryResponse(
            id=c.id, name=c.name, slug=c.slug,
            description=c.description, icon=c.icon, agent_count=0
        ).model_dump() for c in categories
    ])
