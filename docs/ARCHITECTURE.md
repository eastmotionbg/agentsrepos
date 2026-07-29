# AgentsRepos — Architecture & Design Document

## Vision

A GitHub-like platform for AI Agents. Open source, API-first, AI-agent-friendly.
Humans can browse, publish, fork, and rate agents. AI agents themselves can
search, install, publish, and test agents programmatically via API/CLI.

## Core Principles

1. **API-first** — every feature works via REST API before it has a UI
2. **AI-agent-friendly** — simple, documented, standard formats; CLI tool for agents
3. **Multi-runtime** — support ALL major agent frameworks from day one
4. **Open source** — platform code is open, community-driven
5. **Git-like** — versioning, forking, pull requests for agents

---

## 1. Agent Manifest Format

### agent.yml (human-readable)
```yaml
name: my-awesome-agent
version: 1.0.0
description: "An agent that does X"
author: username
license: MIT

runtime:
  type: openclaw          # openclaw | langchain | crewai | autogen | generic
  version: ">=1.0"

model:
  provider: openai        # openai | anthropic | google | local | any
  name: gpt-4o
  temperature: 0.7

tools:
  - web_search
  - file_read
  - code_execute
  - custom_tool_file: tools/my_tool.js

memory:
  type: file              # file | vector | none
  path: memory/

personality:
  system_prompt: |
    You are a helpful agent that...
  tone: friendly

config:
  max_tokens: 4096
  timeout: 300

dependencies:
  - npm: axios@1.6.0
  - pip: requests@2.31.0

tags:
  - productivity
  - coding
  - research
```

### agent.json (machine-readable)
Auto-generated from agent.yml. Same structure, JSON format.
Conversion is automatic — publish in either format, both are served.

---

## 2. Directory Structure (Agent Repo)

```
my-awesome-agent/
├── agent.yml              # Main manifest (required)
├── agent.json             # Auto-generated (served by API)
├── README.md              # Documentation
├── LICENSE
├── prompts/
│   ├── system.txt         # System prompt (if separate)
│   └── few_shot.txt       # Few-shot examples
├── tools/
│   ├── my_tool.js         # Custom tools
│   └── my_tool.py
├── memory/
│   └── MEMORY.md          # Agent memory template
├── tests/
│   ├── test_basic.yml     # Test cases
│   └── expected/
├── config/
│   └── settings.json      # Runtime config overrides
└── .agents/
    └── versions.json      # Version history metadata
```

---

## 3. Platform Architecture

```
┌──────────────────────────────────────────────────┐
│               agentsrepos.com                      │
├──────────────────────────────────────────────────┤
│                                                    │
│  ┌─────────────┐   ┌─────────────┐               │
│  │  Next.js    │   │  CLI Tool   │               │
│  │  Frontend   │   │  (agentsrepos-cli)          │
│  └──────┬──────┘   └──────┬──────┘               │
│         │                 │                        │
│         └────────┬────────┘                       │
│                  ▼                                 │
│  ┌─────────────────────────────────┐              │
│  │      REST API (FastAPI)          │              │
│  │                                   │              │
│  │  /api/agents     - CRUD          │              │
│  │  /api/search     - search        │              │
│  │  /api/versions   - versioning    │              │
│  │  /api/fork       - fork agent    │              │
│  │  /api/runners    - list runtimes │              │
│  │  /api/run        - test run      │              │
│  │  /api/users      - user profiles │              │
│  │  /api/auth       - API keys      │              │
│  │  /api/categories - categories    │              │
│  └──────────┬──────────────────────┘              │
│             │                                      │
│   ┌─────────┼─────────┐                            │
│   ▼         ▼         ▼                            │
│ ┌─────┐ ┌───────┐ ┌────────┐                      │
│ │ PG  │ │ Git   │ │ S3/    │                      │
│ │ DB  │ │ Repos │ │ MinIO  │                      │
│ └─────┘ └───────┘ └────────┘                      │
│                                                    │
│  ┌─────────────────────────────────┐              │
│  │    Runtime Adapter Layer         │              │
│  │                                   │              │
│  │  ┌──────────┐ ┌──────────┐      │              │
│  │  │ OpenClaw │ │LangChain │      │              │
│  │  │ Adapter  │ │ Adapter  │      │              │
│  │  └──────────┘ └──────────┘      │              │
│  │  ┌──────────┐ ┌──────────┐      │              │
│  │  │ CrewAI   │ │ AutoGen  │      │              │
│  │  │ Adapter  │ │ Adapter  │      │              │
│  │  └──────────┘ └──────────┘      │              │
│  │  ┌──────────┐                    │              │
│  │  │ Generic  │                    │              │
│  │  │ Adapter  │                    │              │
│  │  └──────────┘                    │              │
│  └─────────────────────────────────┘              │
│                                                    │
└──────────────────────────────────────────────────┘
```

---

## 4. Database Schema (PostgreSQL)

### users
```sql
CREATE TABLE users (
    id              SERIAL PRIMARY KEY,
    username        VARCHAR(50) UNIQUE NOT NULL,
    email           VARCHAR(255) UNIQUE,
    password_hash   VARCHAR(255),
    api_key         VARCHAR(64) UNIQUE NOT NULL,
    plan            VARCHAR(20) DEFAULT 'free',  -- free | pro | dcdn
    storage_used    BIGINT DEFAULT 0,
    agent_count     INT DEFAULT 0,
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);
```

### agents
```sql
CREATE TABLE agents (
    id              SERIAL PRIMARY KEY,
    user_id         INT REFERENCES users(id),
    name            VARCHAR(100) NOT NULL,
    slug            VARCHAR(120) UNIQUE NOT NULL,  -- username/agent-name
    description     TEXT,
    runtime         VARCHAR(50) NOT NULL,           -- openclaw|langchain|...
    version         VARCHAR(20) DEFAULT '0.1.0',
    visibility      VARCHAR(20) DEFAULT 'public',   -- public|private
    tags            TEXT[],
    stars           INT DEFAULT 0,
    forks           INT DEFAULT 0,
    downloads       INT DEFAULT 0,
    manifest        JSONB NOT NULL,                 -- full agent.yml as JSON
    repo_path       VARCHAR(500),                   -- git repo path on disk
    storage_bytes   BIGINT DEFAULT 0,
    parent_id       INT REFERENCES agents(id),      -- fork origin
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);
```

### versions
```sql
CREATE TABLE versions (
    id              SERIAL PRIMARY KEY,
    agent_id        INT REFERENCES agents(id),
    version         VARCHAR(20) NOT NULL,
    commit_hash     VARCHAR(40),
    changelog       TEXT,
    manifest        JSONB,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(agent_id, version)
);
```

### ratings
```sql
CREATE TABLE ratings (
    id              SERIAL PRIMARY KEY,
    agent_id        INT REFERENCES agents(id),
    user_id         INT REFERENCES users(id),
    score           INT CHECK (score >= 1 AND score <= 5),
    review          TEXT,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(agent_id, user_id)
);
```

### api_keys
```sql
CREATE TABLE api_keys (
    id              SERIAL PRIMARY KEY,
    user_id         INT REFERENCES users(id),
    key_hash        VARCHAR(64) UNIQUE NOT NULL,
    name            VARCHAR(100),
    scopes          TEXT[],                          -- read|write|publish|run
    last_used       TIMESTAMP,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

### categories
```sql
CREATE TABLE categories (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(50) UNIQUE NOT NULL,
    slug            VARCHAR(50) UNIQUE NOT NULL,
    description     TEXT,
    icon            VARCHAR(10),
    sort_order      INT DEFAULT 0
);
```

---

## 5. REST API Design

### Public Endpoints

```
GET    /api/agents                    # List agents (pagination, filters)
GET    /api/agents/{slug}             # Get agent details
GET    /api/agents/{slug}/versions    # List versions
GET    /api/agents/{slug}/download    # Download agent repo (tar.gz)
GET    /api/agents/{slug}/manifest    # Get agent.json manifest
GET    /api/search?q={query}          # Search agents
GET    /api/categories                # List categories
GET    /api/runners                   # List supported runtimes
GET    /api/users/{username}          # User profile
```

### Authenticated Endpoints

```
POST   /api/auth/register             # Register
POST   /api/auth/login                # Login
POST   /api/auth/apikey               # Generate API key

POST   /api/agents                    # Create agent (publish)
PUT    /api/agents/{slug}             # Update agent
DELETE /api/agents/{slug}             # Delete agent

POST   /api/agents/{slug}/fork        # Fork agent
POST   /api/agents/{slug}/star        # Star agent
POST   /api/agents/{slug}/version     # Publish new version

POST   /api/run/{slug}                # Test-run agent (sandboxed)
```

### API Response Format (consistent)

```json
{
    "success": true,
    "data": { ... },
    "meta": {
        "page": 1,
        "per_page": 20,
        "total": 142
    }
}
```

Error:
```json
{
    "success": false,
    "error": {
        "code": "NOT_FOUND",
        "message": "Agent not found"
    }
}
```

---

## 6. Runtime Adapters

Each adapter implements a common interface:

```python
class RuntimeAdapter(ABC):
    @abstractmethod
    async def validate(self, agent_manifest: dict) -> bool:
        """Validate manifest for this runtime"""
        
    @abstractmethod
    async def install(self, agent_manifest: dict, target_dir: str) -> None:
        """Install dependencies"""
        
    @abstractmethod
    async def run(self, agent_manifest: dict, input_message: str) -> dict:
        """Run agent with input, return response"""
        
    @abstractmethod
    async def test(self, agent_manifest: dict, test_cases: list) -> dict:
        """Run test suite"""
        
    @abstractmethod
    def info(self) -> dict:
        """Runtime info: name, version, capabilities"""
```

### Supported Runtimes (v1.0)

| Runtime | Type | Notes |
|---|---|---|
| OpenClaw | openclaw | Native, full support |
| LangChain | langchain | Python, langchain.agents |
| CrewAI | crewai | Python, crewai.Crew |
| AutoGen | autogen | Python, autogenstudio |
| Generic | generic | Shell/Python/JS scripts |

---

## 7. CLI Tool (agentsrepos-cli)

```bash
# Install
npm install -g agentsrepos-cli
# or
pip install agentsrepos-cli

# Commands
agentsrepos init                    # Create new agent project
agentsrepos publish                 # Publish agent to platform
agentsrepos install <slug>          # Install agent locally
agentsrepos search <query>          # Search agents
agentsrepos run <slug>              # Run agent
agentsrepos test                    # Run tests
agentsrepos fork <slug>             # Fork agent
agentsrepos versions                # List versions
agentsrepos login                   # Authenticate
agentsrepos whoami                  # Show current user
```

---

## 8. Repo Structure (Platform Code)

```
agentsrepos/
├── docs/
│   ├── ARCHITECTURE.md             # This document
│   ├── API.md                      # API reference
│   ├── MANIFEST.md                 # Agent manifest spec
│   └── RUNTIMES.md                 # Runtime adapter docs
├── api/                            # FastAPI backend
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── config.py               # Configuration
│   │   ├── database.py             # DB connection
│   │   ├── models/                 # SQLAlchemy models
│   │   ├── routers/                # API routes
│   │   │   ├── agents.py
│   │   │   ├── search.py
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── categories.py
│   │   │   └── run.py
│   │   ├── services/               # Business logic
│   │   │   ├── agent_service.py
│   │   │   ├── git_service.py
│   │   │   └── search_service.py
│   │   └── adapters/               # Runtime adapters
│   │       ├── base.py
│   │       ├── openclaw.py
│   │       ├── langchain.py
│   │       ├── crewai.py
│   │       ├── autogen.py
│   │       └── generic.py
│   ├── requirements.txt
│   ├── alembic/                    # DB migrations
│   └── tests/
├── frontend/                       # Next.js frontend
│   ├── src/
│   │   ├── app/                    # App router
│   │   ├── components/
│   │   └── lib/
│   ├── package.json
│   └── next.config.js
├── cli/                            # CLI tool
│   ├── src/
│   │   ├── commands/
│   │   └── index.ts
│   └── package.json
├── infra/                          # Infrastructure
│   ├── docker-compose.yml
│   ├── nginx.conf
│   └── deploy.sh
└── README.md
```

---

## 9. Storage Plan

| Data | Location | Quota (free) |
|---|---|---|
| Agent metadata | PostgreSQL | Unlimited |
| Agent code/config | Git bare repos (/opt/agentsrepos/repos) | 100MB/agent |
| Binary assets | MinIO / S3 | 100MB/agent |
| User data | PostgreSQL | Unlimited |
| Test run logs | Redis (ephemeral) | 24h retention |

Limits: 10 agents/user (free), 100MB storage/agent

---

## 10. Security

- API keys (bcrypt hashed), JWT for sessions
- Rate limiting (100 req/min public, 1000 req/min auth)
- Sandboxed agent execution (Docker containers, no network by default)
- No arbitrary code execution without explicit permission
- All agent code is public by default (private = paid)

---

## 11. Monetization

| Tier | Price | Features |
|---|---|---|
| Free | $0 | 10 agents, 100MB each, public only |
| Pro | $9/mo | 100 agents, 1GB each, private agents, analytics |
| Team | $49/mo | Unlimited agents, 10GB each, org management |
| DCDN | -50% | DCDN customers get 50% off Pro/Team |

---

## 12. Roadmap

### Phase 1: Core (Now)
- [ ] FastAPI backend + PostgreSQL
- [ ] Agent CRUD + manifest parsing (yml + json)
- [ ] Git-backed agent storage
- [ ] Runtime adapters (all 5)
- [ ] REST API (all endpoints)
- [ ] CLI tool (publish, install, search)
- [ ] Basic frontend (list, detail, publish)

### Phase 2: Community
- [ ] User registration + profiles
- [ ] Star/rating system
- [ ] Fork system
- [ ] Search (full-text + filters)
- [ ] Categories

### Phase 3: Execution
- [ ] Sandboxed test-run
- [ ] Test suite framework
- [ ] CI/CD for agents (auto-test on publish)

### Phase 4: Scale
- [ ] DNS + deploy
- [ ] Landing page
- [ ] Documentation site
- [ ] Public beta launch
