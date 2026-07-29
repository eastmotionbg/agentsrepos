"""SQLAlchemy models matching the DB schema from ARCHITECTURE.md."""
from sqlalchemy import Column, Integer, String, Text, BigInteger, ForeignKey, DateTime, Boolean, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True)
    password_hash = Column(String(255))
    api_key = Column(String(64), unique=True, nullable=False, index=True)
    plan = Column(String(20), default="free")  # free | pro | dcdn
    storage_used = Column(BigInteger, default=0)
    agent_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    agents = relationship("Agent", back_populates="user", foreign_keys="Agent.user_id")
    ratings = relationship("Rating", back_populates="user")


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    slug = Column(String(120), unique=True, nullable=False, index=True)  # username/agent-name
    description = Column(Text)
    runtime = Column(String(50), nullable=False)  # openclaw|langchain|crewai|autogen|generic
    version = Column(String(20), default="0.1.0")
    visibility = Column(String(20), default="public")  # public|private
    tags = Column(ARRAY(Text), default=list)
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    downloads = Column(Integer, default=0)
    manifest = Column(JSONB, nullable=False)  # full agent.yml as JSON
    repo_path = Column(String(500))  # git bare repo path
    storage_bytes = Column(BigInteger, default=0)
    parent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)  # fork origin
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="agents", foreign_keys=[user_id])
    parent = relationship("Agent", remote_side=[id], backref="children")
    versions = relationship("Version", back_populates="agent", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="agent", cascade="all, delete-orphan")


class Version(Base):
    __tablename__ = "versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(Integer, ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    version = Column(String(20), nullable=False)
    commit_hash = Column(String(40))
    changelog = Column(Text)
    manifest = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    agent = relationship("Agent", back_populates="versions")
    __table_args__ = ({"unique_constraint": "versions_agent_id_version_key"},)


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(Integer, ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    score = Column(Integer, nullable=False)  # 1-5
    review = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    agent = relationship("Agent", back_populates="ratings")
    user = relationship("User", back_populates="ratings")
    __table_args__ = (
        CheckConstraint("score >= 1 AND score <= 5", name="ratings_score_check"),
        {"unique_constraint": "ratings_agent_id_user_id_key"},
    )


class ApiKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key_hash = Column(String(64), unique=True, nullable=False, index=True)
    name = Column(String(100))
    scopes = Column(ARRAY(Text), default=list)  # read|write|publish|run
    last_used = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text)
    icon = Column(String(10))
    sort_order = Column(Integer, default=0)
