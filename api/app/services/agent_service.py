"""Agent service — business logic for agent CRUD."""
import secrets
from typing import Optional
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Agent, User, Version
from app.schemas import AgentCreate, AgentUpdate
from app.services.git_service import git_service
from app.config import settings


class AgentService:

    async def create_agent(
        self, db: AsyncSession, user: User, data: AgentCreate
    ) -> Agent:
        """Create a new agent."""
        # Check quota
        if user.agent_count >= settings.MAX_AGENTS_PER_USER and user.plan == "free":
            raise ValueError(f"Agent limit reached ({settings.MAX_AGENTS_PER_USER}). Upgrade to Pro.")

        slug = f"{user.username}/{data.name.lower().replace(' ', '-')}"

        # Check slug uniqueness
        existing = await db.execute(select(Agent).where(Agent.slug == slug))
        if existing.scalar_one_or_none():
            raise ValueError(f"Agent '{slug}' already exists")

        # Init git repo
        repo_path = git_service.init_repo(slug)

        # Commit initial manifest
        import yaml, json
        manifest_yaml = yaml.dump(data.manifest, default_flow_style=False, sort_keys=False)
        manifest_json = json.dumps(data.manifest, indent=2)
        files = {
            "agent.yml": manifest_yaml,
            "agent.json": manifest_json,
            "README.md": f"# {data.name}\n\n{data.description}\n",
            "LICENSE": "MIT" if data.manifest.get("license", "MIT") == "MIT" else "",
        }
        commit_hash = git_service.commit_files(slug, files, f"Initial commit: {data.name} v{data.manifest.get('version', '0.1.0')}")

        # Create agent record
        agent = Agent(
            user_id=user.id,
            name=data.name,
            slug=slug,
            description=data.description,
            runtime=data.runtime,
            version=data.manifest.get("version", "0.1.0"),
            visibility=data.visibility,
            tags=data.tags,
            manifest=data.manifest,
            repo_path=str(repo_path),
        )
        db.add(agent)
        await db.flush()

        # Create first version
        version = Version(
            agent_id=agent.id,
            version=agent.version,
            commit_hash=commit_hash,
            changelog="Initial release",
            manifest=data.manifest,
        )
        db.add(version)

        # Update user count
        await db.execute(
            update(User).where(User.id == user.id).values(agent_count=User.agent_count + 1)
        )

        await db.flush()
        return agent

    async def get_agent(self, db: AsyncSession, slug: str) -> Optional[Agent]:
        """Get agent by slug."""
        result = await db.execute(
            select(Agent)
            .where(Agent.slug == slug)
            .options(selectinload(Agent.user))
        )
        return result.scalar_one_or_none()

    async def get_agent_by_id(self, db: AsyncSession, agent_id: int) -> Optional[Agent]:
        result = await db.execute(
            select(Agent)
            .where(Agent.id == agent_id)
            .options(selectinload(Agent.user))
        )
        return result.scalar_one_or_none()

    async def list_agents(
        self, db: AsyncSession,
        page: int = 1, per_page: int = 20,
        runtime: Optional[str] = None,
        tags: Optional[list[str]] = None,
        sort: str = "newest"
    ) -> tuple[list[Agent], int]:
        """List agents with filtering and pagination."""
        query = select(Agent).where(Agent.visibility == "public").options(selectinload(Agent.user))

        if runtime:
            query = query.where(Agent.runtime == runtime)

        if tags:
            query = query.where(Agent.tags.overlap(tags))

        # Sorting
        if sort == "stars":
            query = query.order_by(Agent.stars.desc())
        elif sort == "downloads":
            query = query.order_by(Agent.downloads.desc())
        elif sort == "updated":
            query = query.order_by(Agent.updated_at.desc())
        else:  # newest
            query = query.order_by(Agent.created_at.desc())

        # Count total
        count_query = select(func.count()).select_from(
            select(Agent).where(Agent.visibility == "public")
        )
        if runtime:
            count_query = count_query.where(Agent.runtime == runtime)

        # Pagination
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page)

        result = await db.execute(query)
        agents = result.scalars().all()

        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        return agents, total

    async def update_agent(
        self, db: AsyncSession, agent: Agent, data: AgentUpdate
    ) -> Agent:
        """Update agent metadata."""
        if data.name is not None:
            agent.name = data.name
        if data.description is not None:
            agent.description = data.description
        if data.visibility is not None:
            agent.visibility = data.visibility
        if data.tags is not None:
            agent.tags = data.tags
        if data.manifest is not None:
            agent.manifest = data.manifest
            # Update git repo too
            import yaml, json
            files = {
                "agent.yml": yaml.dump(data.manifest, default_flow_style=False, sort_keys=False),
                "agent.json": json.dumps(data.manifest, indent=2),
            }
            git_service.commit_files(agent.slug, files, "Update manifest")

        await db.flush()
        return agent

    async def delete_agent(self, db: AsyncSession, agent: Agent):
        """Delete agent and its repo."""
        git_service.delete_repo(agent.slug)
        await db.delete(agent)

    async def search(
        self, db: AsyncSession, query: str,
        page: int = 1, per_page: int = 20
    ) -> tuple[list[Agent], int]:
        """Full-text search on agents."""
        # PostgreSQL ILIKE for simple search
        search_filter = Agent.visibility == "public"
        if query:
            search_filter = search_filter & (
                Agent.name.ilike(f"%{query}%") |
                Agent.description.ilike(f"%{query}%") |
                Agent.slug.ilike(f"%{query}%")
            )

        stmt = select(Agent).where(search_filter).options(selectinload(Agent.user))
        stmt = stmt.order_by(Agent.stars.desc())

        offset = (page - 1) * per_page
        stmt = stmt.offset(offset).limit(per_page)

        result = await db.execute(stmt)
        agents = result.scalars().all()

        count_stmt = select(func.count()).select_from(
            select(Agent).where(search_filter)
        )
        total_result = await db.execute(count_stmt)
        total = total_result.scalar() or 0

        return agents, total

    async def fork_agent(
        self, db: AsyncSession, user: User, agent: Agent
    ) -> Agent:
        """Fork an agent — copies git repo (with history), tracks parent."""
        # Check quota
        if user.agent_count >= settings.MAX_AGENTS_PER_USER and user.plan == "free":
            raise ValueError(f"Agent limit reached ({settings.MAX_AGENTS_PER_USER}). Upgrade to Pro.")

        fork_name = agent.name
        fork_slug = f"{user.username}/{fork_name.lower().replace(' ', '-')}"

        # Check if user already forked this agent with same name
        existing = await db.execute(select(Agent).where(Agent.slug == fork_slug))
        if existing.scalar_one_or_none():
            # Append number
            import re
            m = re.search(r'-(\d+)$', fork_name)
            if m:
                num = int(m.group(1)) + 1
                fork_name = re.sub(r'-\d+$', f'-{num}', fork_name)
            else:
                fork_name = f"{fork_name}-2"
            fork_slug = f"{user.username}/{fork_name.lower().replace(' ', '-')}"

            existing2 = await db.execute(select(Agent).where(Agent.slug == fork_slug))
            if existing2.scalar_one_or_none():
                raise ValueError(f"You already forked this agent. Delete one of your forks first.")

        # Clone git repo (preserves history)
        fork_repo_path = git_service.fork_repo(agent.slug, fork_slug)

        # Update manifest with fork info
        import yaml, json
        fork_manifest = dict(agent.manifest or {})
        fork_manifest['fork_of'] = agent.slug
        fork_manifest['forked_at'] = str(agent.id)
        fork_manifest['version'] = '0.1.0'  # reset version for fork
        if 'name' not in fork_manifest:
            fork_manifest['name'] = fork_name.lower().replace(' ', '-')

        # Commit updated manifest to forked repo
        files = {
            "agent.yml": yaml.dump(fork_manifest, default_flow_style=False, sort_keys=False),
            "agent.json": json.dumps(fork_manifest, indent=2),
        }
        commit_hash = git_service.commit_files(fork_slug, files, f"Forked from {agent.slug}")

        # Create agent record
        new_agent = Agent(
            user_id=user.id,
            name=fork_name,
            slug=fork_slug,
            description=agent.description,
            runtime=agent.runtime,
            version="0.1.0",
            visibility="public",
            tags=agent.tags or [],
            manifest=fork_manifest,
            repo_path=str(fork_repo_path),
            parent_id=agent.id,
        )
        db.add(new_agent)
        await db.flush()

        # Create initial version
        version = Version(
            agent_id=new_agent.id,
            version="0.1.0",
            commit_hash=commit_hash,
            changelog=f"Forked from {agent.slug}",
            manifest=fork_manifest,
        )
        db.add(version)

        # Increment fork count on parent
        agent.forks = (agent.forks or 0) + 1

        # Update user count
        await db.execute(
            update(User).where(User.id == user.id).values(agent_count=User.agent_count + 1)
        )

        await db.flush()
        return new_agent


agent_service = AgentService()
