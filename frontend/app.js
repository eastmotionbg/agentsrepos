/* AgentsRepos — App JS: Auth, Run, Publish */

const AUTH_KEY = 'agentsrepos_auth';

// ─── Auth ───
function getAuth() {
  try { return JSON.parse(localStorage.getItem(AUTH_KEY)); } catch { return null; }
}
function setAuth(data) { localStorage.setItem(AUTH_KEY, JSON.stringify(data)); updateAuthUI(); }
function clearAuth() { localStorage.removeItem(AUTH_KEY); updateAuthUI(); }

function updateAuthUI() {
  const auth = getAuth();
  const badge = document.getElementById('user-badge');
  const publishBtn = document.getElementById('nav-publish');
  if (auth) {
    badge.classList.add('show');
    badge.innerHTML = `<div class="avatar">${auth.username[0].toUpperCase()}</div><span>${auth.username}</span>`;
    publishBtn.style.display = '';
  } else {
    badge.classList.remove('show');
  }
}

function showLogin() {
  document.getElementById('login-modal').classList.add('show');
}
function showRegister() {
  document.getElementById('register-modal').classList.add('show');
}
function closeModals() {
  document.querySelectorAll('.modal-overlay').forEach(m => m.classList.remove('show'));
}

async function doLogin() {
  const username = document.getElementById('login-user').value;
  const password = document.getElementById('login-pass').value;
  if (!username || !password) return;

  try {
    const res = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Login failed');
    
    setAuth({ token: data.data.token, username: data.data.user.username, plan: data.data.user.plan });
    closeModals();
    toast(`✅ Welcome, ${data.data.user.username}!`);
  } catch (e) {
    toast(`❌ ${e.message}`, 'error');
  }
}

async function doRegister() {
  const username = document.getElementById('reg-user').value;
  const email = document.getElementById('reg-email').value;
  const password = document.getElementById('reg-pass').value;
  if (!username || !email || password.length < 8) {
    toast('Password must be at least 8 characters', 'error');
    return;
  }

  try {
    const res = await fetch(`${API_URL}/api/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Registration failed');
    
    setAuth({
      token: data.data.token,
      username: data.data.user.username,
      plan: data.data.user.plan,
      api_key: data.data.api_key,
    });
    closeModals();
    toast(`✅ Registered as ${data.data.user.username}! API Key: ${data.data.api_key.slice(0, 16)}...`);
  } catch (e) {
    toast(`❌ ${e.message}`, 'error');
  }
}

function logout() {
  clearAuth();
  toast('👋 Logged out');
}

// ─── Run Agent ───
async function runAgent(slug) {
  const auth = getAuth();
  const input = document.getElementById('run-input').value.trim() || 'Hello!';
  const output = document.getElementById('run-output');
  const meta = document.getElementById('run-meta');
  
  // Collect user-provided API keys
  const apiKeys = {};
  const keyInputs = document.querySelectorAll('.api-key-input');
  keyInputs.forEach(inp => {
    const provider = inp.dataset.provider;
    const val = inp.value.trim();
    if (val) apiKeys[provider] = val;
  });
  
  output.innerHTML = '<span class="run-loading"></span> Running in sandbox...';
  output.style.color = 'var(--text)';
  meta.innerHTML = '';
  
  const headers = { 'Content-Type': 'application/json' };
  if (auth) headers['Authorization'] = `Bearer ${auth.token}`;
  
  try {
    const res = await fetch(`${API_URL}/api/agents/${slug}/run`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ message: input, timeout: 30, api_keys: apiKeys }),
    });
    const data = await res.json();
    
    if (data.success && data.data.success !== false) {
      output.textContent = data.data.output || '(empty output)';
      output.style.color = 'var(--green)';
    } else {
      output.textContent = data.data?.error || data.detail || 'Run failed';
      output.style.color = '#f85149';
    }
    
    if (data.data?.duration_ms) {
      let metaParts = [`<span>⏱️ ${data.data.duration_ms}ms</span>`];
      if (data.data.model) metaParts.push(`<span>🤖 ${data.data.model}</span>`);
      if (data.data.tokens) metaParts.push(`<span>🔤 ${data.data.tokens.prompt || '?'}→${data.data.tokens.completion || '?'} tokens</span>`);
      meta.innerHTML = metaParts.join('');
    }
  } catch (e) {
    output.textContent = `Error: ${e.message}`;
    output.style.color = '#f85149';
  }
}

// ─── Publish Form ───
function showPublishForm() {
  const auth = getAuth();
  if (!auth) {
    toast('Please login first', 'error');
    showLogin();
    return;
  }
  showView('publish-view');
  document.getElementById('publish-form-area').style.display = 'block';
}

async function doPublish() {
  const auth = getAuth();
  const name = document.getElementById('pub-name').value;
  const description = document.getElementById('pub-desc').value;
  const runtime = document.getElementById('pub-runtime').value;
  const tags = document.getElementById('pub-tags').value;
  const systemPrompt = document.getElementById('pub-prompt').value;
  
  if (!name || !description) {
    toast('Name and description required', 'error');
    return;
  }
  
  const body = {
    name,
    description,
    runtime,
    visibility: 'public',
    tags: tags ? tags.split(',').map(t => t.trim()) : [],
    manifest: {
      name: name.toLowerCase().replace(/\s+/g, '-'),
      version: '1.0.0',
      description,
      license: 'MIT',
      runtime: { type: runtime, version: '>=1.0' },
      model: { provider: 'openai', name: 'gpt-4o' },
      personality: { system_prompt: systemPrompt || `You are ${name}.` },
      tools: [],
      tags: tags ? tags.split(',').map(t => t.trim()) : [],
    }
  };
  
  try {
    const res = await fetch(`${API_URL}/api/agents`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${auth.token}` },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Publish failed');
    
    toast(`✅ Published: ${data.data.slug}`);
    showAgentDetail(data.data.slug);
  } catch (e) {
    toast(`❌ ${e.message}`, 'error');
  }
}

// ─── Star ───
let starredAgents = new Set();

async function starAgent(slug) {
  const auth = getAuth();
  if (!auth) { showLogin(); return; }
  
  const btn = event?.target?.closest('button');
  
  try {
    const res = await fetch(`${API_URL}/api/agents/${slug}/star`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${auth.token}` },
    });
    const data = await res.json();
    if (data.success) {
      const starred = data.data.starred;
      if (starred) { starredAgents.add(slug); toast(`⭐ Starred!`); }
      else { starredAgents.delete(slug); toast(`☆ Unstarred`); }
      
      // Update button text
      if (btn) {
        btn.innerHTML = starred ? '⭐ Starred' : '⭐ Star';
      }
      
      // Update star count on page
      const starEls = document.querySelectorAll(`[data-agent-slug="${slug}"] .star-count`);
      starEls.forEach(el => el.textContent = data.data.stars);
    }
  } catch (e) {
    toast('Star failed', 'error');
  }
}

// ─── Rate ───
async function rateAgent(slug) {
  const auth = getAuth();
  if (!auth) { showLogin(); return; }
  
  const score = parseInt(document.getElementById('rate-score')?.value || 0);
  const review = document.getElementById('rate-review')?.value.trim() || '';
  
  if (!score || score < 1 || score > 5) {
    toast('Select 1-5 stars', 'error');
    return;
  }
  
  try {
    const res = await fetch(`${API_URL}/api/agents/${slug}/rate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${auth.token}` },
      body: JSON.stringify({ score, review }),
    });
    const data = await res.json();
    if (data.success) {
      toast(`✅ Rated ${score}/5!`);
      loadRatings(slug);
      // Clear form
      const reviewInput = document.getElementById('rate-review');
      if (reviewInput) reviewInput.value = '';
    }
  } catch (e) {
    toast('Rating failed', 'error');
  }
}

async function loadRatings(slug) {
  try {
    const res = await fetch(`${API_URL}/api/agents/${slug}/ratings`);
    const data = await res.json();
    if (data.success && data.data.reviews?.length) {
      const panel = document.getElementById('ratings-panel');
      if (!panel) return;
      
      let html = `<div style="margin-bottom:12px;font-size:0.9rem;color:var(--text-muted);">
        <strong style="color:var(--text);font-size:1.1rem;">${data.data.average}</strong> avg · ${data.data.count} review${data.data.count > 1 ? 's' : ''}
      </div>`;
      
      for (const r of data.data.reviews) {
        const stars = '⭐'.repeat(r.score) + '☆'.repeat(5 - r.score);
        html += `<div style="padding:10px 0;border-top:1px solid var(--border);">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-weight:600;font-size:0.85rem;">@${r.username}</span>
            <span style="font-size:0.8rem;">${stars}</span>
          </div>
          ${r.review ? `<p style="margin:6px 0 0;font-size:0.85rem;color:var(--text-muted);">${r.review}</p>` : ''}
        </div>`;
      }
      panel.innerHTML = html;
    }
  } catch (e) {}
}

// ─── Fork ───
async function forkAgent(slug) {
  const auth = getAuth();
  if (!auth) { showLogin(); return; }
  
  try {
    const res = await fetch(`${API_URL}/api/agents/${slug}/fork`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${auth.token}` },
    });
    const data = await res.json();
    if (data.success) {
      toast(`🍴 Forked to ${data.data.slug}`);
      showAgentDetail(data.data.slug);
    }
  } catch (e) {
    toast('Fork failed', 'error');
  }
}

// ─── Toast ───
function toast(msg, type = 'info') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.className = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.className = `toast ${type}`;
  setTimeout(() => t.classList.add('show'), 10);
  setTimeout(() => t.classList.remove('show'), 4000);
}

// ─── Init ───
document.addEventListener('DOMContentLoaded', () => {
  updateAuthUI();
  
  // Close modal on overlay click
  document.querySelectorAll('.modal-overlay').forEach(m => {
    m.addEventListener('click', (e) => {
      if (e.target === m) closeModals();
    });
  });
  
  // ESC closes modals
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModals();
  });
});
