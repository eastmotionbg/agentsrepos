/**
 * AgentsRepos Documentation Content
 * Each section is a key in this object. The router shows/hides based on hash.
 */
window.DOC_SECTIONS = {

  // ─── Introduction ──────────────────────────────────────────────
  'introduction': `
    <h1>📖 Introduction</h1>
    <p>Welcome to <strong>AgentsRepos</strong> — the open source platform for publishing, discovering, forking, and running AI agents.</p>

    <blockquote>
      <strong>Think of it as GitHub for AI Agents.</strong> Instead of code repositories, AgentsRepos hosts
      AI agent definitions (manifests) that can be discovered, installed, forked, and executed
      across multiple runtimes.
    </blockquote>

    <h2>Why AgentsRepos?</h2>
    <ul>
      <li><strong>🌐 Open Source</strong> — Fully open, no vendor lock-in</li>
      <li><strong>🤖 Multi-Runtime</strong> — Supports OpenClaw, LangChain, CrewAI, AutoGen, and custom runtimes</li>
      <li><strong>📦 Standardized Manifests</strong> — <code>agent.yml</code> (human-readable) + <code>agent.json</code> (machine-readable)</li>
      <li><strong>🐳 Sandboxed Execution</strong> — Run any agent in an isolated Docker container</li>
      <li><strong>🔌 API-First</strong> — Everything is accessible via REST API</li>
      <li><strong>🆓 Free to Start</strong> — Generous free tier, no credit card required</li>
    </ul>

    <h2>What Can You Do?</h2>
    <table>
      <tr><th>Action</th><th>Description</th></tr>
      <tr><td>📡 <strong>Publish</strong></td><td>Share your agent with the world</td></tr>
      <tr><td>🔍 <strong>Discover</strong></td><td>Search and browse agents by runtime, tags, or category</td></tr>
      <tr><td>📥 <strong>Install</strong></td><td>Download and use agents locally</td></tr>
      <tr><td>🍴 <strong>Fork</strong></td><td>Create your own version of an existing agent</td></tr>
      <tr><td>▶️ <strong>Run</strong></td><td>Execute agents in a secure sandbox</td></tr>
      <tr><td>⭐ <strong>Star</strong></td><td>Bookmark agents you find useful</td></tr>
    </table>

    <h2>Supported Runtimes</h2>
    <ul>
      <li><code>openclaw</code> — Full agentic capabilities (tools, memory, autonomous)</li>
      <li><code>langchain</code> — Chains, tools, RAG</li>
      <li><code>crewai</code> — Multi-agent crews with roles</li>
      <li><code>autogen</code> — Multi-agent conversations</li>
      <li><code>generic</code> — Bring your own runtime</li>
    </ul>

    <p>Ready to start? Check out the <a href="#quickstart">Quick Start</a> guide.</p>
  `,

  // ─── Quick Start ───────────────────────────────────────────────
  'quickstart': `
    <h1>🚀 Quick Start</h1>
    <p>Get up and running with AgentsRepos in under 5 minutes.</p>

    <h2>1. Create an Account</h2>
    <p>You can register via the <a href="/">web interface</a> or the CLI:</p>
    <pre><code># Via CLI
agentsrepos register

# Or via API
curl -X POST https://agentsrepos.com/api/auth/register \\
  -H "Content-Type: application/json" \\
  -d '{
    "username": "myuser",
    "email": "me@example.com",
    "password": "mypassword123"
  }'</code></pre>

    <div class="callout">
      <strong>💡 Save your API key!</strong> You'll get an <code>ar_live_...</code> API key on registration.
      Store it securely — it won't be shown again.
    </div>

    <h2>2. Create an Agent Project</h2>
    <pre><code># Install CLI
npm install -g agentsrepos-cli

# Login
agentsrepos login

# Create a new agent
agentsrepos init my-first-agent
cd my-first-agent</code></pre>

    <p>This creates a project with:</p>
    <pre><code>my-first-agent/
├── agent.yml          # Human-readable manifest
├── agent.json         # Machine-readable manifest
├── prompts/
│   └── system.txt     # System prompt template
├── tools/             # Custom tools
├── tests/             # Test files
├── README.md
└── .gitignore</code></pre>

    <h2>3. Edit Your Agent</h2>
    <p>Open <code>agent.yml</code> and customize:</p>
    <pre><code>name: my-first-agent
version: 0.1.0
description: A helpful AI agent that does amazing things
author: myuser
license: MIT

runtime:
  type: openclaw
  version: ">=1.0"

model:
  provider: openai
  name: gpt-4o
  temperature: 0.7

personality:
  system_prompt: "You are a helpful assistant that excels at..."

tools:
  - web_search
  - file_read

tags:
  - productivity
  - assistant</code></pre>

    <h2>4. Publish!</h2>
    <pre><code>agentsrepos publish</code></pre>

    <p>Your agent is now live at <code>https://agentsrepos.com/myuser/my-first-agent</code> 🎉</p>

    <h2>5. Run It</h2>
    <pre><code># Via CLI
agentsrepos run myuser/my-first-agent

# Via API
curl -X POST https://agentsrepos.com/api/agents/myuser/my-first-agent/run \\
  -H "Content-Type: application/json" \\
  -d '{"message": "Hello!"}'</code></pre>

    <p>Or use the <strong>▶ Run in Sandbox</strong> button on the web interface.</p>
  `,

  // ─── Installation ──────────────────────────────────────────────
  'installation': `
    <h1>📦 Installation</h1>

    <h2>CLI Tool</h2>
    <p>The AgentsRepos CLI requires <strong>Node.js 18+</strong>.</p>

    <pre><code># Install globally via npm
npm install -g agentsrepos-cli

# Verify installation
agentsrepos --version
agentsrepos --help</code></pre>

    <h2>Authentication</h2>
    <p>After installing, authenticate with your account:</p>
    <pre><code># Interactive login
agentsrepos login

# Or register a new account
agentsrepos register</code></pre>

    <p>The CLI stores credentials in <code>~/.agentsrepos/config.json</code>.</p>

    <h2>Direct API Access</h2>
    <p>You don't need the CLI — the REST API is fully documented at
    <a href="/api/docs">/api/docs</a> (Swagger/OpenAPI).</p>

    <pre><code># Set your API key
export AGENTSREPOS_API_KEY="ar_live_yourkey"

# Or use Bearer token
curl -H "Authorization: Bearer YOUR_TOKEN" \\
  https://agentsrepos.com/api/agents</code></pre>

    <h2>Self-Hosting</h2>
    <p>AgentsRepos is open source. To self-host:</p>
    <pre><code>git clone https://github.com/agentsrepos/agentsrepos
cd agentsrepos/infra
docker compose up -d</code></pre>

    <p>Requirements:</p>
    <ul>
      <li>Docker + Docker Compose</li>
      <li>Python 3.12+ (for development)</li>
      <li>PostgreSQL 16+ (included in Docker Compose)</li>
      <li>Redis 7+ (included in Docker Compose)</li>
    </ul>
  `,

  // ─── What is AgentsRepos ───────────────────────────────────────
  'what-is-agentsrepos': `
    <h1>🤔 What is AgentsRepos?</h1>

    <p>AgentsRepos is a <strong>registry and marketplace for AI agents</strong>. It provides
    a standardized way to package, distribute, and execute AI agents across different
    frameworks and runtimes.</p>

    <h2>The Problem</h2>
    <p>Today, AI agents are built in silos:</p>
    <ul>
      <li>An OpenClaw agent can't easily be shared with LangChain users</li>
      <li>No standard format for defining agent capabilities</li>
      <li>No central place to discover quality agents</li>
      <li>Reinventing the wheel for common agent patterns</li>
    </ul>

    <h2>The Solution</h2>
    <p>AgentsRepos provides:</p>
    <ol>
      <li><strong>Standard Manifest Format</strong> — One <code>agent.yml</code> works everywhere</li>
      <li><strong>Runtime Adapters</strong> — Each runtime knows how to execute the manifest</li>
      <li><strong>Git-Backed Storage</strong> — Every agent is a git repo (version history, diffs)</li>
      <li><strong>Sandbox Runner</strong> — Test agents safely in isolated Docker containers</li>
      <li><strong>Discovery</strong> — Search, tags, categories, ratings</li>
      <li><strong>Forking</strong> — Build on top of existing agents</li>
    </ol>

    <h2>Architecture Overview</h2>
    <pre><code>┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Web UI    │────▶│   REST API   │────▶│ PostgreSQL  │
│ (HTML/JS)   │     │  (FastAPI)   │     │   + Redis   │
└─────────────┘     └──────┬───────┘     └─────────────┘
                           │
                    ┌──────┴───────┐
                    │  Git Service │
                    │ (bare repos) │
                    └──────┬───────┘
                           │
                    ┌──────┴───────┐
                    │   Sandbox    │
                    │  (Docker)    │
                    └──────────────┘</code></pre>

    <h2>Comparison</h2>
    <table>
      <tr><th>Feature</th><th>GitHub</th><th>AgentsRepos</th></tr>
      <tr><td>Unit of sharing</td><td>Code repository</td><td>AI Agent</td></tr>
      <tr><td>Manifest</td><td>package.json / .git</td><td>agent.yml / agent.json</td></tr>
      <tr><td>Versioning</td><td>Git tags/releases</td><td>Git + semver</td></tr>
      <tr><td>Discovery</td><td>Topics, stars</td><td>Tags, categories, stars</td></tr>
      <tr><td>Forking</td><td>✅</td><td>✅</td></tr>
      <tr><td>Execution</td><td>GitHub Actions</td><td>Sandbox Runner</td></tr>
      <tr><td>API</td><td>REST + GraphQL</td><td>REST (OpenAPI)</td></tr>
    </table>
  `,

  // ─── Agent Manifest ────────────────────────────────────────────
  'agent-manifest': `
    <h1>📋 Agent Manifest</h1>
    <p>The manifest is the heart of every agent. It defines what the agent is, how it behaves, and what it needs.</p>

    <h2>Two Formats</h2>
    <table>
      <tr><th>File</th><th>Audience</th><th>Description</th></tr>
      <tr><td><code>agent.yml</code></td><td>Humans 👤</td><td>Readable, easy to edit, comments allowed</td></tr>
      <tr><td><code>agent.json</code></td><td>Machines 🤖</td><td>Canonical, validated, API responses</td></tr>
    </table>
    <p>The CLI auto-generates <code>agent.json</code> from <code>agent.yml</code>.</p>

    <h2>Full Schema</h2>
    <pre><code># agent.yml — Full reference

# ─── Required Fields ───
name: my-agent              # lowercase, hyphens (a-z, 0-9, -)
version: 1.0.0              # Semantic versioning (semver)
description: "What this agent does"
author: username
license: MIT

runtime:
  type: openclaw            # openclaw | langchain | crewai | autogen | generic
  version: ">=1.0"          # runtime version constraint

# ─── Model Configuration ───
model:
  provider: openai          # openai | anthropic | google | local | etc.
  name: gpt-4o              # model identifier
  temperature: 0.7          # 0.0 - 2.0
  max_tokens: 4096          # optional, defaults to model max

# ─── Personality ───
personality:
  system_prompt: |
    You are a helpful assistant that...
    Multi-line prompts are supported.
  greeting: "Hello! How can I help?"

# ─── Tools ───
tools:
  - web_search              # built-in tool names
  - web_fetch
  - file_read
  - file_write
  - exec                    # shell execution

# ─── Memory ───
memory:
  type: file                # file | redis | none
  path: memory/             # storage path
  max_size: 10MB            # optional limit

# ─── Configuration ───
config:
  max_tokens: 4096          # response token limit
  timeout: 300              # execution timeout (seconds)
  max_iterations: 10        # agentic loop limit
  custom_field: value       # runtime-specific config

# ─── Dependencies ───
dependencies:
  - name: some-package
    version: ">=1.0"
    runtime: npm            # npm | pip | cargo

# ─── Tags & Category ───
tags:
  - productivity
  - assistant
category: Productivity

# ─── Metadata ───
homepage: https://example.com
repository: https://github.com/user/repo
keywords:
  - chat
  - helper</code></pre>

    <h2>Minimal Example</h2>
    <pre><code>name: hello-world
version: 1.0.0
description: "A simple greeting agent"
runtime:
  type: openclaw
  version: ">=1.0"
model:
  provider: openai
  name: gpt-4o
personality:
  system_prompt: "You are a friendly greeter."</code></pre>

    <h2>Validation Rules</h2>
    <ul>
      <li><code>name</code> — lowercase, 3-64 chars, alphanumeric + hyphens</li>
      <li><code>version</code> — must follow <a href="https://semver.org">semver</a></li>
      <li><code>runtime.type</code> — must be one of the supported runtimes</li>
      <li><code>model.provider</code> + <code>model.name</code> — required together</li>
      <li><code>personality.system_prompt</code> — recommended, max 10,000 chars</li>
    </ul>

    <div class="callout-tip">
      <strong>💡 Tip:</strong> Run <code>agentsrepos init</code> to generate a valid manifest
      with interactive prompts. It handles all the boilerplate for you.
    </div>
  `,

  // ─── Runtimes ──────────────────────────────────────────────────
  'runtimes': `
    <h1>⚙️ Runtimes</h1>
    <p>AgentsRepos supports multiple AI agent runtimes. Each runtime has its own adapter that knows how to execute manifests.</p>

    <h2>Supported Runtimes</h2>

    <h3>1. OpenClaw <span class="badge badge-get">Recommended</span></h3>
    <p>Full agentic runtime with tools, memory, multi-modal support, and autonomous capabilities.</p>
    <table>
      <tr><th>Capability</th><th>Supported</th></tr>
      <tr><td>Chat</td><td>✅</td></tr>
      <tr><td>Tools</td><td>✅</td></tr>
      <tr><td>Memory</td><td>✅ (file-based)</td></tr>
      <tr><td>Multi-modal</td><td>✅ (images, PDFs)</td></tr>
      <tr><td>Autonomous loops</td><td>✅</td></tr>
    </table>
    <pre><code>runtime:
  type: openclaw
  version: ">=1.0"</code></pre>

    <h3>2. LangChain</h3>
    <p>Build agents with chains, tools, and retrieval-augmented generation (RAG).</p>
    <table>
      <tr><th>Capability</th><th>Supported</th></tr>
      <tr><td>Chat</td><td>✅</td></tr>
      <tr><td>Tools</td><td>✅</td></tr>
      <tr><td>RAG</td><td>✅</td></tr>
      <tr><td>Chains</td><td>✅</td></tr>
      <tr><td>Agents</td><td>✅</td></tr>
    </table>

    <h3>3. CrewAI</h3>
    <p>Multi-agent system where agents have roles, goals, and work together in crews.</p>
    <table>
      <tr><th>Capability</th><th>Supported</th></tr>
      <tr><td>Multi-agent</td><td>✅</td></tr>
      <tr><td>Task delegation</td><td>✅</td></tr>
      <tr><td>Role-based</td><td>✅</td></tr>
      <tr><td>Sequential processes</td><td>✅</td></tr>
    </table>

    <h3>4. AutoGen</h3>
    <p>Microsoft's framework for multi-agent conversations and code execution.</p>
    <table>
      <tr><th>Capability</th><th>Supported</th></tr>
      <tr><td>Multi-agent</td><td>✅</td></tr>
      <tr><td>Conversation</td><td>✅</td></tr>
      <tr><td>Code execution</td><td>✅</td></tr>
      <tr><td>Group chat</td><td>✅</td></tr>
    </table>

    <h3>5. Generic</h3>
    <p>Bring your own runtime. Define a custom entry point and AgentsRepos will execute it.</p>
    <pre><code>runtime:
  type: generic
  version: "any"

config:
  entry_point: main.py      # Python script to run
  interpreter: python3       # interpreter/command
  args:                      # CLI arguments
    - "--verbose"</code></pre>

    <h2>Choosing a Runtime</h2>
    <table>
      <tr><th>Use Case</th><th>Recommended</th></tr>
      <tr><td>General-purpose assistant</td><td>OpenClaw</td></tr>
      <tr><td>Document Q&A with RAG</td><td>LangChain</td></tr>
      <tr><td>Multi-agent team tasks</td><td>CrewAI</td></tr>
      <tr><td>Code generation + execution</td><td>AutoGen</td></tr>
      <tr><td>Custom framework</td><td>Generic</td></tr>
    </table>
  `,

  // ─── Sandbox ───────────────────────────────────────────────────
  'sandbox': `
    <h1>🐳 Sandbox Execution</h1>
    <p>The Sandbox Runner lets you execute any agent in a secure, isolated Docker container — no local setup required.</p>

    <h2>How It Works</h2>
    <pre><code>1. Agent code is fetched from git repo
2. A Docker container is created:
   - Image: node:22-slim (OpenClaw) or python:3.12-slim (others)
   - Memory: 256MB limit
   - CPU: 0.5 cores
   - Network: disabled (no internet)
   - Filesystem: read-only (except /tmp)
3. Runtime-specific run script executes
4. Output is captured and returned
5. Container is destroyed</code></pre>

    <h2>Running an Agent</h2>
    <pre><code># Via web UI — click "Run in Sandbox" on any agent page

# Via API
curl -X POST https://agentsrepos.com/api/agents/USERNAME/AGENT_NAME/run \\
  -H "Content-Type: application/json" \\
  -d '{
    "message": "Your input message",
    "timeout": 30,
    "network": false
  }'</code></pre>

    <h3>Parameters</h3>
    <table>
      <tr><th>Param</th><th>Type</th><th>Default</th><th>Description</th></tr>
      <tr><td><code>message</code></td><td>string</td><td>"Hello!"</td><td>Input message for the agent</td></tr>
      <tr><td><code>timeout</code></td><td>int</td><td>30</td><td>Max execution time (seconds, max 60)</td></tr>
      <tr><td><code>network</code></td><td>bool</td><td>false</td><td>Allow network access (requires auth)</td></tr>
    </table>

    <h3>Response</h3>
    <pre><code>{
  "success": true,
  "data": {
    "success": true,
    "output": "Agent response text here",
    "error": null,
    "duration_ms": 234,
    "container": "sandbox_sb_12345_my-agent"
  }
}</code></pre>

    <h2>Limitations</h2>
    <div class="callout">
      <ul>
        <li><strong>256MB RAM</strong> — Agents with heavy memory needs may fail</li>
        <li><strong>30s default timeout</strong> — Max 60s even with auth</li>
        <li><strong>No network by default</strong> — Agents can't access the internet unless explicitly enabled</li>
        <li><strong>Read-only filesystem</strong> — Only <code>/tmp</code> is writable</li>
        <li><strong>No GPU</strong> — CPU-only execution</li>
      </ul>
    </div>

    <div class="callout-tip">
      <strong>💡 Tip:</strong> The sandbox is designed for quick tests and demos.
      For production use, <a href="#install-agent">install the agent locally</a>.
    </div>
  `,

  // ─── Publish Agent ─────────────────────────────────────────────
  'publish-agent': `
    <h1>📡 Publishing an Agent</h1>
    <p>Share your agent with the world. Publishing creates a git-backed repository and makes your agent discoverable.</p>

    <h2>Prerequisites</h2>
    <ul>
      <li>An AgentsRepos account (<a href="#auth">get one free</a>)</li>
      <li>The <a href="#installation">CLI installed</a> (or use the web UI)</li>
      <li>A valid <code>agent.yml</code> or <code>agent.json</code></li>
    </ul>

    <h2>Via CLI (Recommended)</h2>
    <pre><code># 1. Create agent project (if not done)
agentsrepos init my-agent
cd my-agent

# 2. Edit agent.yml — customize name, description, tools, etc.

# 3. Publish
agentsrepos publish</code></pre>

    <p>Output:</p>
    <pre><code>✅ Published: myuser/my-agent
   Version: 0.1.0
   URL: https://agentsrepos.com/myuser/my-agent</code></pre>

    <h2>Via Web UI</h2>
    <ol>
      <li>Click <strong>+ Publish</strong> in the top navigation</li>
      <li>Fill in the form: name, description, runtime, tags, system prompt</li>
      <li>Click <strong>🚀 Publish Agent</strong></li>
    </ol>

    <h2>Via REST API</h2>
    <pre><code>curl -X POST https://agentsrepos.com/api/agents \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "My Agent",
    "description": "A great agent",
    "runtime": "openclaw",
    "visibility": "public",
    "tags": ["productivity"],
    "manifest": {
      "name": "my-agent",
      "version": "1.0.0",
      "description": "A great agent",
      "license": "MIT",
      "runtime": {"type": "openclaw", "version": ">=1.0"},
      "model": {"provider": "openai", "name": "gpt-4o"},
      "personality": {"system_prompt": "You are..."},
      "tools": []
    }
  }'</code></pre>

    <h2>Updating an Agent</h2>
    <p>To publish a new version, update the <code>version</code> field in your manifest and publish again:</p>
    <pre><code># Edit agent.yml, bump version
version: 1.1.0

# Publish update
agentsrepos publish</code></pre>

    <h2>Visibility</h2>
    <table>
      <tr><th>Type</th><th>Description</th></tr>
      <tr><td><code>public</code></td><td>Visible to everyone, appears in search</td></tr>
      <tr><td><code>private</code></td><td>Only visible to the owner (coming soon)</td></tr>
    </table>

    <h2>Free Tier Limits</h2>
    <ul>
      <li>Maximum <strong>10 agents</strong> per account</li>
      <li>Maximum <strong>100MB storage</strong> per agent</li>
      <li>Sandbox runs: <strong>50/day</strong></li>
    </ul>
  `,

  // ─── Install Agent ─────────────────────────────────────────────
  'install-agent': `
    <h1>📥 Installing an Agent</h1>
    <p>Download and use agents locally with full capabilities (no sandbox limits).</p>

    <h2>Via CLI</h2>
    <pre><code># Install an agent
agentsrepos install username/agent-name

# This downloads the agent to ./username_agent-name/
cd username_agent-name</code></pre>

    <h2>Via API (Download as tar)</h2>
    <pre><code>curl -L -o agent.tar \\
  https://agentsrepos.com/api/agents/username/agent-name/download

tar xzf agent.tar</code></pre>

    <h2>Via Git Clone</h2>
    <p>Every agent is backed by a git repository:</p>
    <pre><code>git clone https://agentsrepos.com/git/username/agent-name.git</code></pre>

    <h2>Running Locally</h2>
    <p>After installing, you can run the agent with your preferred runtime:</p>
    <pre><code># For OpenClaw agents
openclaw run ./agent/

# For LangChain agents
python -m langchain.run ./agent/main.py

# For Generic agents
python ./agent/main.py "Your input"</code></pre>

    <div class="callout">
      <strong>⚠️ Security:</strong> Always review agent code before running locally.
      Agents from untrusted sources may contain malicious instructions.
    </div>
  `,

  // ─── Run Agent ─────────────────────────────────────────────────
  'run-agent': `
    <h1>▶️ Running an Agent</h1>
    <p>Three ways to run an agent: Sandbox, Local, and API.</p>

    <h2>1. Sandbox (Quick Test)</h2>
    <p>Run any agent in a secure Docker container without installing anything:</p>
    <pre><code># Web UI: Click "▶ Run in Sandbox" on any agent page
# API:
curl -X POST https://agentsrepos.com/api/agents/USERNAME/AGENT/run \\
  -H "Content-Type: application/json" \\
  -d '{"message": "Hello!"}'</code></pre>
    <p>See <a href="#sandbox">Sandbox Execution</a> for details.</p>

    <h2>2. Local (Full Power)</h2>
    <pre><code># Install first
agentsrepos install username/agent-name

# Then run with the appropriate runtime
cd username_agent-name

# OpenClaw runtime
openclaw run .

# The agent uses your local API keys
# Make sure to set environment variables:
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."</code></pre>

    <h2>3. API Integration</h2>
    <p>For apps that want to call agents programmatically:</p>
    <pre><code>const response = await fetch(
  "https://agentsrepos.com/api/agents/USERNAME/AGENT/run",
  {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer YOUR_TOKEN",
    },
    body: JSON.stringify({
      message: "What's the weather?",
      timeout: 60,
    }),
  }
);

const result = await response.json();
console.log(result.data.output);</code></pre>

    <h2>Choosing a Method</h2>
    <table>
      <tr><th>Method</th><th>Best For</th><th>Network</th><th>Time Limit</th></tr>
      <tr><td>Sandbox</td><td>Quick tests, demos</td><td>❌ (default)</td><td>30-60s</td></tr>
      <tr><td>Local</td><td>Development, production</td><td>✅</td><td>Unlimited</td></tr>
      <tr><td>API</td><td>App integration</td><td>Configurable</td><td>60s</td></tr>
    </table>
  `,

  // ─── Fork Agent ────────────────────────────────────────────────
  'fork-agent': `
    <h1>🍴 Forking an Agent</h1>
    <p>Create your own version of an existing agent. The original is referenced, and you can modify freely.</p>

    <h2>Via CLI</h2>
    <pre><code>agentsrepos fork username/agent-name</code></pre>

    <h2>Via Web UI</h2>
    <p>Click the <strong>🍴 Fork</strong> button on any agent's detail page.</p>

    <h2>Via API</h2>
    <pre><code>curl -X POST https://agentsrepos.com/api/agents/USERNAME/AGENT/fork \\
  -H "Authorization: Bearer YOUR_TOKEN"</code></pre>

    <h2>After Forking</h2>
    <ul>
      <li>The forked agent appears under <code>your-username/agent-name</code></li>
      <li>A <code>parent_id</code> links back to the original</li>
      <li>You can modify the manifest, tools, and prompts</li>
      <li>The fork count increments on the original</li>
    </ul>

    <div class="callout-tip">
      <strong>💡 Best Practice:</strong> Always credit the original author in your fork's description.
    </div>
  `,

  // ─── Auth ──────────────────────────────────────────────────────
  'auth': `
    <h1>🔐 Authentication</h1>
    <p>AgentsRepos uses two authentication methods: <strong>JWT tokens</strong> and <strong>API keys</strong>.</p>

    <h2>JWT Tokens</h2>
    <p>Obtained via login or registration. Short-lived (24h).</p>
    <pre><code>POST /api/auth/login
POST /api/auth/register</code></pre>

    <p>Use in requests:</p>
    <pre><code>Authorization: Bearer &lt;jwt-token&gt;</code></pre>

    <h2>API Keys</h2>
    <p>Generated on registration (starts with <code>ar_live_</code>). Long-lived, no expiration.</p>
    <p>Use in requests:</p>
    <pre><code>Authorization: Bearer ar_live_yourkey123...</code></pre>

    <p>Generate a new key:</p>
    <pre><code>POST /api/auth/apikey
Headers: Authorization: Bearer &lt;jwt-token&gt;</code></pre>

    <h2>Which to Use?</h2>
    <table>
      <tr><th>Method</th><th>Best For</th><th>Expiration</th></tr>
      <tr><td>JWT Token</td><td>Web sessions, CLI login</td><td>24 hours</td></tr>
      <tr><td>API Key</td><td>CI/CD, scripts, integrations</td><td>Never (revoke manually)</td></tr>
    </table>

    <h2>CLI Authentication</h2>
    <pre><code># Interactive login (saves to ~/.agentsrepos/config.json)
agentsrepos login

# Register new account
agentsrepos register

# Check current user
agentsrepos whoami</code></pre>

    <h2>Environment Variable</h2>
    <pre><code>export AGENTSREPOS_API_KEY="ar_live_..."</code></pre>
  `,

  // ─── CLI Overview ──────────────────────────────────────────────
  'cli-overview': `
    <h1>💻 CLI Overview</h1>
    <p>The <code>agentsrepos</code> CLI is the primary tool for interacting with the platform.</p>

    <h2>Installation</h2>
    <pre><code>npm install -g agentsrepos-cli</code></pre>

    <h2>Quick Reference</h2>
    <pre><code>agentsrepos &lt;command&gt; [options]

Commands:
  init [name]       Create a new agent project
  publish           Publish current directory as an agent
  install &lt;slug&gt;    Install an agent locally
  search &lt;query&gt;    Search for agents
  run &lt;slug&gt;        Run an agent in sandbox
  fork &lt;slug&gt;       Fork an agent
  login             Login with username/password
  register          Register a new account
  whoami            Show current user
  list              List your published agents
  runners           List supported runtimes
  info &lt;slug&gt;       Show agent details

Options:
  -V, --version     Output version number
  -h, --help        Display help</code></pre>

    <h2>Configuration</h2>
    <p>Stored in <code>~/.agentsrepos/config.json</code>:</p>
    <pre><code>{
  "token": "eyJhbG...",
  "username": "myuser",
  "plan": "free",
  "api_key": "ar_live_..."
}</code></pre>

    <h2>Environment Variables</h2>
    <table>
      <tr><th>Variable</th><th>Default</th><th>Description</th></tr>
      <tr><td><code>AGENTSREPOS_API</code></td><td>https://agentsrepos.com</td><td>API base URL</td></tr>
      <tr><td><code>AGENTSREPOS_API_KEY</code></td><td>—</td><td>Override API key</td></tr>
    </table>
  `,

  // ─── CLI Commands ──────────────────────────────────────────────
  'cli-commands': `
    <h1>📚 CLI Command Reference</h1>

    <h2>agentsrepos init</h2>
    <p>Create a new agent project with a valid manifest.</p>
    <pre><code>agentsrepos init [name] [options]

# Interactive
agentsrepos init

# With name
agentsrepos init my-agent</code></pre>
    <p>Creates: <code>agent.yml</code>, <code>agent.json</code>, <code>README.md</code>, <code>prompts/</code>, <code>tools/</code>, <code>tests/</code></p>

    <h2>agentsrepos publish</h2>
    <p>Publish the current directory as an agent. Requires <code>agent.yml</code> or <code>agent.json</code>.</p>
    <pre><code>agentsrepos publish</code></pre>

    <h2>agentsrepos search</h2>
    <p>Search for public agents.</p>
    <pre><code>agentsrepos search "code reviewer"
agentsrepos search "translation"</code></pre>

    <h2>agentsrepos install</h2>
    <p>Download an agent to the current directory.</p>
    <pre><code>agentsrepos install username/agent-name</code></pre>

    <h2>agentsrepos run</h2>
    <p>Run an agent in the sandbox.</p>
    <pre><code>agentsrepos run username/agent-name</code></pre>

    <h2>agentsrepos fork</h2>
    <p>Fork an agent to your account.</p>
    <pre><code>agentsrepos fork username/agent-name</code></pre>

    <h2>agentsrepos login</h2>
    <pre><code>agentsrepos login
# Prompts for username and password</code></pre>

    <h2>agentsrepos register</h2>
    <pre><code>agentsrepos register
# Prompts for username, email, password</code></pre>

    <h2>agentsrepos whoami</h2>
    <pre><code>agentsrepos whoami
# 👤 myuser (free)</code></pre>

    <h2>agentsrepos list</h2>
    <p>List your published agents.</p>
    <pre><code>agentsrepos list</code></pre>

    <h2>agentsrepos runners</h2>
    <p>List all supported runtimes and their capabilities.</p>
    <pre><code>agentsrepos runners</code></pre>

    <h2>agentsrepos info</h2>
    <p>Show detailed information about an agent.</p>
    <pre><code>agentsrepos info username/agent-name</code></pre>
  `,

  // ─── API Overview ──────────────────────────────────────────────
  'api-overview': `
    <h1>🔌 REST API Overview</h1>
    <p>The AgentsRepos API is RESTful, JSON-based, and fully documented via OpenAPI/Swagger.</p>

    <h2>Base URL</h2>
    <pre><code>https://agentsrepos.com/api</code></pre>

    <h2>Interactive Docs</h2>
    <p>Full Swagger UI at <a href="/api/docs" target="_blank">https://agentsrepos.com/api/docs</a></p>

    <h2>Response Format</h2>
    <p>All responses use a consistent envelope:</p>
    <pre><code>// Success
{
  "success": true,
  "data": { ... },
  "meta": { "page": 1, "per_page": 20, "total": 42 }
}

// Error
{
  "detail": "Error message"
  // or
  "detail": { "code": "VALIDATION_ERROR", "errors": [...] }
}</code></pre>

    <h2>Rate Limits</h2>
    <table>
      <tr><th>Tier</th><th>Requests/min</th><th>Sandbox runs/day</th></tr>
      <tr><td>Free</td><td>60</td><td>50</td></tr>
      <tr><td>Pro</td><td>600</td><td>1,000</td></tr>
      <tr><td>Team</td><td>6,000</td><td>10,000</td></tr>
    </table>

    <h2>Pagination</h2>
    <pre><code>GET /api/agents?page=2&per_page=20

// Response includes:
"meta": { "page": 2, "per_page": 20, "total": 42 }</code></pre>
  `,

  // ─── API Auth ──────────────────────────────────────────────────
  'api-auth': `
    <h1>🔑 API: Authentication</h1>

    <h2>Register</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/auth/register</code></p>
    <pre><code>Request:
{
  "username": "myuser",
  "email": "me@example.com",
  "password": "minimum8chars"
}

Response (201):
{
  "success": true,
  "data": {
    "user": { "id": 1, "username": "myuser", "plan": "free" },
    "token": "eyJhbG...",
    "api_key": "ar_live_abc123..."
  }
}</code></pre>

    <h2>Login</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/auth/login</code></p>
    <pre><code>Request:
{
  "username": "myuser",
  "password": "minimum8chars"
}

Response:
{
  "success": true,
  "data": {
    "user": { "id": 1, "username": "myuser", "plan": "free" },
    "token": "eyJhbG..."
  }
}</code></pre>

    <h2>Generate API Key</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/auth/apikey</code></p>
    <pre><code>Headers: Authorization: Bearer &lt;jwt-token&gt;

Response:
{
  "success": true,
  "data": { "api_key": "ar_live_xyz789..." }
}</code></pre>
  `,

  // ─── API Agents ────────────────────────────────────────────────
  'api-agents': `
    <h1>📦 API: Agents</h1>

    <h2>List Agents</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents</code></p>
    <pre><code>Query params:
  page        int     Default: 1
  per_page    int     Default: 20, max: 100
  runtime     string  Filter by runtime (openclaw, langchain, etc.)
  tags        string  Comma-separated tag filter
  sort        string  newest | stars | downloads | updated</code></pre>

    <h2>Search</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents/search?q=query</code></p>

    <h2>Get Agent</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents/{username}/{agent_name}</code></p>

    <h2>Get Manifest</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents/{username}/{agent_name}/manifest?format=json|yaml</code></p>

    <h2>Download (tar)</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents/{username}/{agent_name}/download</code></p>

    <h2>Versions</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents/{username}/{agent_name}/versions</code></p>

    <h2>Publish</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/agents</code> <em>(auth required)</em></p>
    <pre><code>{
  "name": "My Agent",
  "description": "Description",
  "runtime": "openclaw",
  "visibility": "public",
  "tags": ["tag1"],
  "manifest": { ... }
}</code></pre>

    <h2>Update</h2>
    <p><span class="badge badge-put">PUT</span> <code>/api/agents/{username}/{agent_name}</code> <em>(owner only)</em></p>

    <h2>Delete</h2>
    <p><span class="badge badge-del">DELETE</span> <code>/api/agents/{username}/{agent_name}</code> <em>(owner only)</em></p>

    <h2>Fork</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/agents/{username}/{agent_name}/fork</code> <em>(auth required)</em></p>

    <h2>Star</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/agents/{username}/{agent_name}/star</code> <em>(auth required)</em></p>

    <h2>List Runtimes</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/agents/runners</code></p>
  `,

  // ─── API Users ─────────────────────────────────────────────────
  'api-users': `
    <h1>👤 API: Users</h1>

    <h2>Get User Profile</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/users/{username}</code></p>
    <pre><code>Response:
{
  "success": true,
  "data": {
    "username": "myuser",
    "plan": "free",
    "agent_count": 3,
    "storage_used": 15420,
    "agents": [...]
  }
}</code></pre>

    <h2>Categories</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/categories</code></p>
    <pre><code>Response:
{
  "success": true,
  "data": [
    {"id": 1, "name": "Productivity", "description": "..."},
    {"id": 2, "name": "Coding", "description": "..."},
    ...
  ]
}</code></pre>

    <h2>Health Check</h2>
    <p><span class="badge badge-get">GET</span> <code>/api/health</code></p>
    <pre><code>{"status": "ok", "version": "0.1.0"}</code></pre>
  `,

  // ─── API Run ───────────────────────────────────────────────────
  'api-run': `
    <h1>🐳 API: Sandbox Run</h1>

    <h2>Run Agent</h2>
    <p><span class="badge badge-post">POST</span> <code>/api/agents/{username}/{agent_name}/run</code></p>

    <h3>Request Body</h3>
    <pre><code>{
  "message": "Your input text",   // string, default: "Hello!"
  "timeout": 30,                  // int, default: 30, max: 60
  "network": false                // bool, default: false
}</code></pre>

    <h3>Example</h3>
    <pre><code>curl -X POST \\
  https://agentsrepos.com/api/agents/agentsrepos/code-reviewer/run \\
  -H "Content-Type: application/json" \\
  -d '{
    "message": "Review: function add(a,b){return a+b}",
    "timeout": 30
  }'</code></pre>

    <h3>Response</h3>
    <pre><code>{
  "success": true,
  "data": {
    "success": true,
    "output": "[OpenClaw Sandbox] Agent received: Review: ...",
    "error": null,
    "duration_ms": 234,
    "container": "sandbox_sb_1785338766_..."
  }
}</code></pre>

    <h3>Error Cases</h3>
    <table>
      <tr><th>HTTP</th><th>Code</th><th>Description</th></tr>
      <tr><td>404</td><td>NOT_FOUND</td><td>Agent doesn't exist</td></tr>
      <tr><td>500</td><td>SANDBOX_ERROR</td><td>Container failed to start</td></tr>
      <tr><td>504</td><td>TIMEOUT</td><td>Agent exceeded time limit</td></tr>
    </table>
  `,

  // ─── FAQ ───────────────────────────────────────────────────────
  'faq': `
    <h1>❓ FAQ</h1>

    <h2>Is AgentsRepos free?</h2>
    <p>Yes! The free tier includes 10 agents, 100MB storage each, and 50 sandbox runs per day. See <a href="#pricing">Pricing</a> for paid plans.</p>

    <h2>Do I need to install anything?</h2>
    <p>No. You can browse, search, and run agents entirely from the web UI. The CLI is optional but recommended for publishing agents.</p>

    <h2>What's the difference between agent.yml and agent.json?</h2>
    <p><code>agent.yml</code> is for humans (supports comments, easier to read). <code>agent.json</code> is the canonical format used by the API. The CLI auto-converts between them.</p>

    <h2>Can I run agents without an API key for a model provider?</h2>
    <p>In the sandbox, yes — the sandbox uses mock responses for demonstration. For local execution, you need your own API keys (OpenAI, Anthropic, etc.).</p>

    <h2>Is my agent code public?</h2>
    <p>By default, yes — published agents are public. Private agents are coming in a future release.</p>

    <h2>Can I delete my agent?</h2>
    <p>Yes, via <code>DELETE /api/agents/{username}/{name}</code> or <code>agentsrepos</code> CLI (coming soon). This removes the agent and its git repo.</p>

    <h2>How is AgentsRepos different from Hugging Face?</h2>
    <p>Hugging Face focuses on models. AgentsRepos focuses on <strong>agents</strong> — the combination of a model, tools, personality, and configuration that makes up an autonomous AI assistant.</p>

    <h2>Can I self-host?</h2>
    <p>Yes! AgentsRepos is fully open source. See <a href="#installation">Installation → Self-Hosting</a>.</p>

    <h2>What programming languages are supported?</h2>
    <p>Any. The agent manifest is language-agnostic. The runtime adapters handle execution:
      OpenClaw (Node.js), LangChain/CrewAI/AutoGen (Python), Generic (any language).</p>

    <h2>How do I report bugs or request features?</h2>
    <p>Open an issue on <a href="https://github.com/agentsrepos">GitHub</a> or contact us.</p>
  `,

  // ─── Pricing ───────────────────────────────────────────────────
  'pricing': `
    <h1>💰 Pricing</h1>

    <h2>Free — $0/month</h2>
    <ul>
      <li>10 agents</li>
      <li>100MB storage per agent</li>
      <li>50 sandbox runs per day</li>
      <li>Public agents only</li>
      <li>Community support</li>
    </ul>

    <h2>Pro — $9/month</h2>
    <ul>
      <li>100 agents</li>
      <li>1GB storage per agent</li>
      <li>1,000 sandbox runs per day</li>
      <li>Private agents</li>
      <li>Network-enabled sandbox</li>
      <li>Priority support</li>
    </ul>

    <h2>Team — $49/month</h2>
    <ul>
      <li>Unlimited agents</li>
      <li>5GB storage per agent</li>
      <li>10,000 sandbox runs per day</li>
      <li>Team collaboration</li>
      <li>Organization accounts</li>
      <li>SSO + audit logs</li>
      <li>Dedicated support</li>
    </ul>

    <div class="callout-tip">
      <strong>DCDN Customers:</strong> Get 50% off all paid plans. Contact support for the discount code.
    </div>

    <h2>Limits</h2>
    <table>
      <tr><th>Feature</th><th>Free</th><th>Pro</th><th>Team</th></tr>
      <tr><td>Agents</td><td>10</td><td>100</td><td>Unlimited</td></tr>
      <tr><td>Storage/agent</td><td>100MB</td><td>1GB</td><td>5GB</td></tr>
      <tr><td>Sandbox runs/day</td><td>50</td><td>1,000</td><td>10,000</td></tr>
      <tr><td>API requests/min</td><td>60</td><td>600</td><td>6,000</td></tr>
      <tr><td>Sandbox timeout</td><td>30s</td><td>60s</td><td>120s</td></tr>
      <tr><td>Sandbox network</td><td>❌</td><td>✅</td><td>✅</td></tr>
    </table>
  `,

  // ─── Community ─────────────────────────────────────────────────
  'community': `
    <h1>👥 Community</h1>

    <h2>GitHub</h2>
    <p><a href="https://github.com/agentsrepos">github.com/agentsrepos</a> — Source code, issues, feature requests</p>

    <h2>Contributing</h2>
    <p>AgentsRepos is open source (MIT license). We welcome contributions:</p>
    <ul>
      <li>🐛 <a href="#">Report bugs</a></li>
      <li>💡 <a href="#">Request features</a></li>
      <li>🔧 <a href="#">Submit pull requests</a></li>
      <li>📖 <a href="#">Improve documentation</a></li>
      <li>⭐ <a href="#">Star the repo</a></li>
    </ul>

    <h2>Code of Conduct</h2>
    <p>Be respectful. Be constructive. Be welcoming. We follow the <a href="https://contributor-covenant.org">Contributor Covenant</a>.</p>

    <h2>Stay Updated</h2>
    <ul>
      <li>Watch the GitHub repo for releases</li>
      <li>Follow us for updates</li>
    </ul>

    <h2>Contact</h2>
    <ul>
      <li>📧 admin@agentsrepos.com</li>
      <li>🐙 <a href="https://github.com/agentsrepos">GitHub</a></li>
    </ul>
  `,

};
