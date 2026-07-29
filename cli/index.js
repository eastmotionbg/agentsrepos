#!/usr/bin/env node
/**
 * AgentsRepos CLI v0.1.0
 * 
 * Usage:
 *   agentsrepos init [name]        Create new agent project
 *   agentsrepos publish             Publish agent to platform
 *   agentsrepos install <slug>      Install agent locally
 *   agentsrepos search <query>     Search agents
 *   agentsrepos run <slug>         Run agent (local)
 *   agentsrepos test                Run tests
 *   agentsrepos fork <slug>        Fork agent
 *   agentsrepos star <slug>         Star/unstar an agent (toggle)
 *   agentsrepos rate <slug> <1-5>   Rate an agent (+ optional review)
 *   agentsrepos ratings <slug>      Show ratings & reviews
 *   agentsrepos login              Authenticate
 *   agentsrepos whoami             Show current user
 *   agentsrepos list               List your agents
 */

const { Command } = require('commander');
const fs = require('fs');
const path = require('path');
const os = require('os');
const YAML = require('yaml');
const { execSync } = require('child_process');

// Default API URL (override with AGENTSREPOS_API env var)
const API_URL = process.env.AGENTSREPOS_API || 'https://agentsrepos.com';
const CONFIG_DIR = path.join(os.homedir(), '.agentsrepos');
const CONFIG_FILE = path.join(CONFIG_DIR, 'config.json');

const program = new Command();

program
  .name('agentsrepos')
  .description('CLI for AgentsRepos — the GitHub for AI Agents')
  .version('0.1.0');

// ─── Helpers ───
function loadConfig() {
  if (!fs.existsSync(CONFIG_FILE)) return {};
  return JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'));
}

function saveConfig(config) {
  if (!fs.existsSync(CONFIG_DIR)) fs.mkdirSync(CONFIG_DIR, { recursive: true });
  fs.writeFileSync(CONFIG_FILE, JSON.stringify(config, null, 2));
}

function prompt(message) {
  const readline = require('readline').createInterface({ input: process.stdin, output: process.stdout });
  return new Promise(resolve => readline.question(message, ans => { readline.close(); resolve(ans.trim()); }));
}

function promptHidden(message) {
  const readline = require('readline').createInterface({ input: process.stdin, output: process.stdout });
  return new Promise(resolve => {
    const onData = char => { if (char !== '\r' && char !== '\n') process.stdout.write('\x1B[2K\x1B[1G'); };
    readline.input.on('data', onData);
    readline.question(message, ans => {
      readline.input.removeListener('data', onData);
      readline.close();
      process.stdout.write('\n');
      resolve(ans.trim());
    });
  });
}

function getToken() {
  const config = loadConfig();
  if (!config.token) {
    console.error('❌ Not authenticated. Run: agentsrepos login');
    process.exit(1);
  }
  return config.token;
}

function getApiKey() {
  const config = loadConfig();
  return config.api_key || null;
}

async function apiRequest(method, endpoint, body = null, auth = true) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) {
    const config = loadConfig();
    if (config.token) headers['Authorization'] = `Bearer ${config.token}`;
    else if (config.api_key) headers['Authorization'] = `Bearer ${config.api_key}`;
  }
  
  const opts = { method, headers };
  if (body) opts.body = JSON.stringify(body);
  
  const res = await fetch(`${API_URL}${endpoint}`, opts);
  const data = await res.json();
  
  if (!res.ok) {
    console.error(`❌ API Error (${res.status}): ${JSON.stringify(data.detail || data.error || data)}`);
    process.exit(1);
  }
  return data;
}

// ─── Commands ───

program
  .command('login')
  .description('Login with username/email and password')
  .option('-u, --username <user>', 'Username or email')
  .option('-p, --password <pass>', 'Password')
  .action(async (cmd) => {
    const username = cmd.username || await prompt('Username or email: ');
    const password = cmd.password || await promptHidden('Password: ');
    
    const res = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    
    if (!res.ok) {
      const err = await res.json();
      console.error(`❌ Login failed: ${err.detail || 'Unknown error'}`);
      process.exit(1);
    }
    
    const data = await res.json();
    const config = {
      token: data.data.token,
      username: data.data.user.username,
      plan: data.data.user.plan,
    };
    saveConfig(config);
    console.log(`✅ Logged in as ${config.username} (${config.plan})`);
  });

program
  .command('register')
  .description('Register a new account')
  .option('-u, --username <user>', 'Username (min 3 chars)')
  .option('-e, --email <email>', 'Email')
  .option('-p, --password <pass>', 'Password (min 8 chars)')
  .action(async (cmd) => {
    const username = cmd.username || await prompt('Username: ');
    const email = cmd.email || await prompt('Email: ');
    const password = cmd.password || await promptHidden('Password (min 8): ');
    
    if (username.length < 3) { console.error('❌ Username must be at least 3 chars'); process.exit(1); }
    if (password.length < 8) { console.error('❌ Password must be at least 8 chars'); process.exit(1); }
    
    const res = await fetch(`${API_URL}/api/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password }),
    });
    
    if (!res.ok) {
      const err = await res.json();
      console.error(`❌ Registration failed: ${err.detail || 'Unknown error'}`);
      process.exit(1);
    }
    
    const data = await res.json();
    saveConfig({
      token: data.data.token,
      api_key: data.data.api_key,
      username: data.data.user.username,
      plan: data.data.user.plan,
    });
    console.log(`✅ Registered as ${data.data.user.username}`);
    console.log(`🔑 API Key: ${data.data.api_key}`);
    console.log(`   (Save this — it won't be shown again)`);
  });

program
  .command('whoami')
  .description('Show current authenticated user')
  .action(() => {
    const config = loadConfig();
    if (!config.token) {
      console.log('❌ Not logged in');
      return;
    }
    console.log(`👤 ${config.username} (${config.plan})`);
    if (config.api_key) console.log(`🔑 API Key: ${config.api_key.slice(0, 16)}...`);
  });

program
  .command('init [name]')
  .description('Create a new agent project')
  .option('-r, --runtime <type>', 'Runtime (openclaw|langchain|crewai|autogen|generic)', 'openclaw')
  .option('-d, --description <desc>', 'Description')
  .option('--provider <name>', 'Model provider', 'openai')
  .option('--model <name>', 'Model name', 'gpt-4o')
  .action(async (name, cmd) => {
    if (!name) name = await prompt('Agent name [my-agent]: ') || 'my-agent';
    
    const dir = path.resolve(name);
    if (fs.existsSync(dir)) {
      console.error(`❌ Directory "${name}" already exists`);
      process.exit(1);
    }
    
    const runtime = cmd.runtime;
    const description = cmd.description || await prompt('Description: ');
    const model_provider = cmd.provider;
    const model_name = cmd.model;
    
    fs.mkdirSync(dir, { recursive: true });
    fs.mkdirSync(path.join(dir, 'prompts'), { recursive: true });
    fs.mkdirSync(path.join(dir, 'tools'), { recursive: true });
    fs.mkdirSync(path.join(dir, 'tests'), { recursive: true });
    
    // agent.yml
    const manifest = {
      name: name.toLowerCase().replace(/\s+/g, '-'),
      version: '0.1.0',
      description: description || 'A new AI agent',
      author: loadConfig().username || 'anonymous',
      license: 'MIT',
      runtime: { type: runtime, version: '>=1.0' },
      model: { provider: model_provider, name: model_name, temperature: 0.7 },
      personality: {
        system_prompt: `You are ${name}, a helpful AI agent.`,
      },
      tools: [],
      memory: { type: 'file', path: 'memory/' },
      config: { max_tokens: 4096, timeout: 300 },
      dependencies: [],
      tags: [],
    };
    
    fs.writeFileSync(path.join(dir, 'agent.yml'), YAML.stringify(manifest));
    fs.writeFileSync(path.join(dir, 'agent.json'), JSON.stringify(manifest, null, 2));
    
    // README.md
    fs.writeFileSync(path.join(dir, 'README.md'), `# ${name}\n\n${description || 'A new AI agent'}\n\n## Installation\n\n\`\`\`bash\nagentsrepos install ${loadConfig().username || 'username'}/${name.toLowerCase().replace(/\s+/g, '-')}\n\`\`\`\n\n## Usage\n\n\`\`\`bash\nagentsrepos run .\n\`\`\`\n`);
    
    // .gitignore
    fs.writeFileSync(path.join(dir, '.gitignore'), 'node_modules/\n__pycache__/\n.env\nmemory/\n');
    
    // system prompt template
    fs.writeFileSync(path.join(dir, 'prompts', 'system.txt'), `You are ${name}, a helpful AI agent.\n`);
    
    console.log(`✅ Created agent "${name}" in ./${name}/`);
    console.log(`   Runtime: ${runtime}`);
    console.log(`   Model: ${model_provider}/${model_name}`);
    console.log(`\nNext steps:`);
    console.log(`  cd ${name}`);
    console.log(`  agentsrepos publish`);
  });

program
  .command('publish')
  .description('Publish current directory as an agent')
  .action(async () => {
    const manifestPath = path.join(process.cwd(), 'agent.yml');
    const jsonPath = path.join(process.cwd(), 'agent.json');
    
    let manifest;
    if (fs.existsSync(manifestPath)) {
      manifest = YAML.parse(fs.readFileSync(manifestPath, 'utf8'));
    } else if (fs.existsSync(jsonPath)) {
      manifest = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
    } else {
      console.error('❌ No agent.yml or agent.json found in current directory');
      process.exit(1);
    }
    
    const config = loadConfig();
    if (!config.token && !config.api_key) {
      console.error('❌ Not authenticated. Run: agentsrepos login');
      process.exit(1);
    }
    
    const result = await apiRequest('POST', '/api/agents', {
      name: manifest.name,
      description: manifest.description || '',
      runtime: manifest.runtime?.type || 'generic',
      visibility: 'public',
      tags: manifest.tags || [],
      manifest: manifest,
    });
    
    console.log(`✅ Published: ${result.data.slug}`);
    console.log(`   Version: ${result.data.version}`);
    console.log(`   URL: ${API_URL}/api/agents/${result.data.slug}`);
  });

program
  .command('search <query>')
  .description('Search for agents')
  .action(async (query) => {
    const result = await apiRequest('GET', `/api/agents/search?q=${encodeURIComponent(query)}`, null, false);
    
    if (!result.data.length) {
      console.log('No agents found.');
      return;
    }
    
    console.log(`\n🔍 Search results (${result.meta.total} found):\n`);
    for (const agent of result.data) {
      console.log(`  ${agent.slug}  ⭐${agent.stars}  📥${agent.downloads}`);
      console.log(`    ${agent.description?.slice(0, 80) || ''}`);
      console.log(`    Runtime: ${agent.runtime} | Tags: ${(agent.tags || []).join(', ')}`);
      console.log('');
    }
  });

program
  .command('install <slug>')
  .description('Install an agent locally')
  .action(async (slug) => {
    const res = await fetch(`${API_URL}/api/agents/${slug}/download`);
    if (!res.ok) {
      console.error(`❌ Agent not found: ${slug}`);
      process.exit(1);
    }
    
    const tar = require('child_process').spawn('tar', ['-xz']);
    const dirName = slug.replace('/', '_');
    const targetDir = path.join(process.cwd(), dirName);
    
    if (!fs.existsSync(targetDir)) fs.mkdirSync(targetDir, { recursive: true });
    
    // Download and extract
    const { pipeline } = require('stream/promises');
    await pipeline(res.body, tar.stdin);
    
    console.log(`✅ Installed: ${slug} → ./${dirName}/`);
  });

program
  .command('list')
  .description('List your published agents')
  .action(async () => {
    const config = loadConfig();
    if (!config.username) {
      console.error('❌ Not authenticated');
      process.exit(1);
    }
    
    const result = await apiRequest('GET', `/api/users/${config.username}`, null, false);
    
    if (!result.data.agents.length) {
      console.log('You have no published agents yet.');
      return;
    }
    
    console.log(`\n📦 Your agents (${result.data.agents.length}):\n`);
    for (const agent of result.data.agents) {
      console.log(`  ${agent.slug}  v${agent.version}  ⭐${agent.stars}  📥${agent.downloads}`);
      console.log(`    ${agent.description?.slice(0, 80) || ''}`);
      console.log('');
    }
  });

program
  .command('fork <slug>')
  .description('Fork an agent (e.g. agentsrepos/web-search-pro)')
  .action(async (slug) => {
    const result = await apiRequest('POST', `/api/agents/${slug}/fork`);
    const d = result.data;
    console.log(`\n✅ Forked successfully!\n`);
    console.log(`   ${slug} → ${d.slug}`);
    console.log(`   Runtime: ${d.runtime}`);
    console.log(`   Version: ${d.version} (reset from parent)`);
    if (d.parent_id) console.log(`   Parent ID: ${d.parent_id}`);
    console.log(`\n   Install: agentsrepos install ${d.slug}`);
    console.log(`   Run:     agentsrepos run ${d.slug}`);
  });

program
  .command('star <slug>')
  .description('Star/unstar an agent (toggle)')
  .action(async (slug) => {
    const result = await apiRequest('POST', `/api/agents/${slug}/star`);
    const d = result.data;
    if (d.starred) {
      console.log(`⭐ Starred! ${slug} has ${d.stars} star${d.stars !== 1 ? 's' : ''}.`);
    } else {
      console.log(`☆ Unstarred. ${slug} has ${d.stars} star${d.stars !== 1 ? 's' : ''}.`);
    }
  });

program
  .command('rate <slug> <score> [review]')
  .description('Rate an agent (score 1-5, optional review text)')
  .action(async (slug, score, review) => {
    const s = parseInt(score);
    if (!s || s < 1 || s > 5) {
      console.error('❌ Score must be 1-5');
      process.exit(1);
    }
    const body = { score: s, review: review || '' };
    const result = await apiRequest('POST', `/api/agents/${slug}/rate`, body);
    const d = result.data;
    console.log(`✅ Rated ${slug}: ${d.score}/5`);
    if (d.average) console.log(`   Average: ${d.average}/5 (${d.count} review${d.count !== 1 ? 's' : ''})`);
  });

program
  .command('ratings <slug>')
  .description('Show ratings and reviews for an agent')
  .action(async (slug) => {
    const result = await apiRequest('GET', `/api/agents/${slug}/ratings`);
    const d = result.data;
    if (!d.reviews || d.reviews.length === 0) {
      console.log(`\nNo reviews yet for ${slug}.`);
      return;
    }
    console.log(`\n📋 ${slug} — ${d.average}/5 (${d.count} reviews)\n`);
    for (const r of d.reviews) {
      const stars = '⭐'.repeat(r.score) + '☆'.repeat(5 - r.score);
      console.log(`  ${stars}  @${r.username}`);
      if (r.review) console.log(`     "${r.review}"`);
      console.log('');
    }
  });

program
  .command('runners')
  .description('List supported runtimes')
  .action(async () => {
    const result = await apiRequest('GET', '/api/agents/runners', null, false);
    console.log('\n🤖 Supported runtimes:\n');
    for (const r of result.data) {
      console.log(`  ${r.type.padEnd(12)} v${r.version}  ${r.description}`);
      console.log(`    Capabilities: ${r.capabilities.join(', ')}`);
      console.log('');
    }
  });

program
  .command('info <slug>')
  .description('Show agent details')
  .action(async (slug) => {
    const result = await apiRequest('GET', `/api/agents/${slug}`, null, false);
    const a = result.data;
    
    console.log(`\n📦 ${a.slug}`);
    console.log(`   Name: ${a.name}`);
    console.log(`   Version: ${a.version}`);
    console.log(`   Runtime: ${a.runtime}`);
    console.log(`   Author: ${a.user?.username || 'unknown'}`);
    console.log(`   Stars: ${a.stars} | Forks: ${a.forks} | Downloads: ${a.downloads}`);
    console.log(`   Tags: ${(a.tags || []).join(', ')}`);
    console.log(`   Description: ${a.description || ''}`);
    console.log(`   Created: ${a.created_at}`);
    console.log('');
  });

program.parse();
