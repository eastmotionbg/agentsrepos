"""
Agent sandbox runner — executes agents in isolated Docker containers.
Supports: OpenAI, Anthropic, Google, Z.ai (GLM), DeepSeek, Local/Ollama
Users provide their own API keys via the Run panel — keys are never stored.
"""
import asyncio
import json
import subprocess
import shutil
import os
import time


class SandboxRunner:

    DEFAULT_LIMITS = {"memory": "512m", "cpus": "1.0", "timeout": 60}
    RUNTIME_IMAGES = {
        "openclaw": "node:22-slim",
        "langchain": "python:3.12-slim",
        "crewai": "python:3.12-slim",
        "autogen": "python:3.12-slim",
        "generic": "python:3.12-slim",
    }
    SHARED_DIR_CONTAINER = "/tmp/shared"
    SHARED_DIR_HOST = "/tmp"

    async def run_agent(self, manifest, message, runtime, repo_slug,
                        timeout=30, enable_network=False, user_api_keys=None):
        start = time.time()
        image = self.RUNTIME_IMAGES.get(runtime, "python:3.12-slim")
        await self._ensure_image(image)

        run_id = f"sb_{int(start)}_{repo_slug.replace('/', '_')}"
        work_dir = os.path.join(self.SHARED_DIR_CONTAINER, run_id)
        work_dir_host = os.path.join(self.SHARED_DIR_HOST, run_id)
        os.makedirs(work_dir, exist_ok=True)
        container_name = f"sandbox_{run_id}"

        try:
            model_config = manifest.get("model", {})
            provider = model_config.get("provider", "openai")
            model_name = model_config.get("name", "gpt-4o-mini")
            temperature = model_config.get("temperature", 0.7)
            max_tokens = model_config.get("max_tokens", 2048)
            system_prompt = manifest.get("personality", {}).get("system_prompt",
                "You are a helpful AI assistant.")
            tools = manifest.get("tools", [])

            # Network needed for remote LLM calls
            needs_network = provider not in ("local", "ollama", "none")
            use_network = enable_network or needs_network

            # Build run script
            run_script = self._build_run_script(
                manifest, runtime, provider, model_name,
                temperature, max_tokens, system_prompt, message, tools
            )
            script_path = os.path.join(work_dir, "run.sh")
            with open(script_path, "w") as f:
                f.write(run_script)
            os.chmod(script_path, 0o755)

            # Extract agent code from git
            from app.services.git_service import git_service
            if git_service.repo_exists(repo_slug):
                tar_bytes = git_service.archive(repo_slug)
                agent_dir = os.path.join(work_dir, "agent")
                os.makedirs(agent_dir, exist_ok=True)
                import tarfile, io
                with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
                    tar.extractall(agent_dir)

            # Build env vars
            env_vars = ["-e", f"INPUT_MESSAGE={message}", "-e", "PYTHONUNBUFFERED=1"]
            uk = user_api_keys or {}
            for key_name in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY",
                             "GEMINI_API_KEY", "ZAI_API_KEY", "DEEPSEEK_API_KEY",
                             "MOONSHOT_API_KEY"]:
                val = uk.get(key_name, "") or os.environ.get(key_name, "")
                if val:
                    env_vars.extend(["-e", f"{key_name}={val}"])

            network_flag = "bridge" if use_network else "none"
            cmd = [
                "docker", "run", "--name", container_name, "--rm",
                "--network", network_flag,
                "--memory", self.DEFAULT_LIMITS["memory"],
                "--cpus", self.DEFAULT_LIMITS["cpus"],
                "--read-only", "--tmpfs", "/tmp:size=64m",
                "-v", f"{work_dir_host}:/workspace",
                *env_vars,
                "--entrypoint", "bash",
                image, "/workspace/run.sh",
            ]

            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
                try:
                    stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout + 10)
                except asyncio.TimeoutError:
                    proc.kill()
                    await proc.wait()
                    subprocess.run(["docker", "kill", container_name], capture_output=True)
                    return {"success": False, "output": "",
                            "error": f"Timed out after {timeout}s",
                            "duration_ms": int((time.time() - start) * 1000),
                            "container": container_name}

                duration_ms = int((time.time() - start) * 1000)
                output = stdout.decode('utf-8', errors='replace').strip()
                error = stderr.decode('utf-8', errors='replace').strip()

                output_file = os.path.join(work_dir, "output.json")
                if os.path.exists(output_file):
                    try:
                        with open(output_file) as f:
                            structured = json.load(f)
                        return {
                            "success": structured.get("status") != "error",
                            "output": structured.get("response", output),
                            "error": structured.get("error") or (error if proc.returncode != 0 else None),
                            "duration_ms": duration_ms,
                            "container": container_name,
                            "model": structured.get("model", f"{provider}/{model_name}"),
                            "tokens": structured.get("tokens"),
                        }
                    except (json.JSONDecodeError, IOError):
                        pass

                return {"success": proc.returncode == 0, "output": output,
                        "error": error if proc.returncode != 0 else None,
                        "duration_ms": duration_ms, "container": container_name}

            except Exception as e:
                return {"success": False, "output": "", "error": f"Execution error: {e}",
                        "duration_ms": int((time.time() - start) * 1000), "container": container_name}
        finally:
            shutil.rmtree(work_dir, ignore_errors=True)
            subprocess.run(["docker", "rm", "-f", container_name], capture_output=True)

    def _build_run_script(self, manifest, runtime, provider, model, temp, max_tok,
                          system_prompt, message, tools):
        def esc(s):
            return (s or "").replace("\\", "\\\\").replace("'", "\\'").replace("`", "\\`")

        sp = esc(system_prompt)
        msg = esc(message)
        tj = json.dumps(tools)

        if runtime == "openclaw":
            return self._openclaw_script(provider, model, temp, max_tok, sp, msg, tj)
        elif runtime in ("langchain", "crewai", "autogen"):
            return self._python_script(runtime, provider, model, temp, max_tok, sp, msg, tj)
        else:
            entry = manifest.get("config", {}).get("entry_point", "main.py")
            return self._generic_script(entry, provider, model, temp, max_tok, sp, msg, tj)

    # ─── Provider LLM call snippets (shared) ───

    PROVIDER_SNIPPETS = {
        "openai": '''
    const apiKey = process.env.OPENAI_API_KEY;
    if (!apiKey) return { error: "OPENAI_API_KEY not set. Add it in the Run panel." };
    const res = await fetch("https://api.openai.com/v1/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": `Bearer ${apiKey}` },
      body: JSON.stringify({
        model: MODEL, messages: [
          { role: "system", content: SYS },
          { role: "user", content: MSG },
        ], temperature: TEMP, max_tokens: MAXTOK,
      }),
    });
    if (!res.ok) return { error: `OpenAI error (${res.status}): ${await res.text()}` };
    const d = await res.json();
    return { response: d.choices[0].message.content, model: d.model,
             tokens: { prompt: d.usage?.prompt_tokens, completion: d.usage?.completion_tokens } };
''',
        "anthropic": '''
    const apiKey = process.env.ANTHROPIC_API_KEY;
    if (!apiKey) return { error: "ANTHROPIC_API_KEY not set. Add it in the Run panel." };
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-api-key": apiKey, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({
        model: MODEL, system: SYS,
        messages: [{ role: "user", content: MSG }],
        temperature: TEMP, max_tokens: MAXTOK,
      }),
    });
    if (!res.ok) return { error: `Anthropic error (${res.status}): ${await res.text()}` };
    const d = await res.json();
    return { response: d.content[0].text, model: d.model,
             tokens: { prompt: d.usage?.input_tokens, completion: d.usage?.output_tokens } };
''',
        "google": '''
    const apiKey = process.env.GOOGLE_API_KEY || process.env.GEMINI_API_KEY;
    if (!apiKey) return { error: "GOOGLE_API_KEY not set. Add it in the Run panel." };
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${MODEL}:generateContent?key=${apiKey}`;
    const res = await fetch(url, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contents: [{ parts: [{ text: SYS + "\\n\\nUser: " + MSG }] }],
        generationConfig: { temperature: TEMP, maxOutputTokens: MAXTOK },
      }),
    });
    if (!res.ok) return { error: `Google error (${res.status}): ${await res.text()}` };
    const d = await res.json();
    return { response: d.candidates[0].content.parts[0].text, model: MODEL, tokens: null };
''',
        "zai": '''
    const apiKey = process.env.ZAI_API_KEY;
    if (!apiKey) return { error: "ZAI_API_KEY not set. Add it in the Run panel." };
    const res = await fetch("https://open.bigmodel.cn/api/paas/v4/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": `Bearer ${apiKey}` },
      body: JSON.stringify({
        model: MODEL, messages: [
          { role: "system", content: SYS },
          { role: "user", content: MSG },
        ], temperature: TEMP, max_tokens: MAXTOK,
      }),
    });
    if (!res.ok) return { error: `Z.ai error (${res.status}): ${await res.text()}` };
    const d = await res.json();
    return { response: d.choices[0].message.content, model: d.model || MODEL,
             tokens: { prompt: d.usage?.prompt_tokens, completion: d.usage?.completion_tokens } };
''',
        "deepseek": '''
    const apiKey = process.env.DEEPSEEK_API_KEY;
    if (!apiKey) return { error: "DEEPSEEK_API_KEY not set. Add it in the Run panel." };
    const res = await fetch("https://api.deepseek.com/v1/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": `Bearer ${apiKey}` },
      body: JSON.stringify({
        model: MODEL, messages: [
          { role: "system", content: SYS },
          { role: "user", content: MSG },
        ], temperature: TEMP, max_tokens: MAXTOK,
      }),
    });
    if (!res.ok) return { error: `DeepSeek error (${res.status}): ${await res.text()}` };
    const d = await res.json();
    return { response: d.choices[0].message.content, model: d.model,
             tokens: { prompt: d.usage?.prompt_tokens, completion: d.usage?.completion_tokens } };
''',
        "fallback": '''
    return { response: `[${PROVIDER}/${MODEL}] No remote LLM configured.\\n\\nSystem: ${SYS}\\n\\nUser: ${MSG}`, model: PROVIDER + "/" + MODEL, tokens: null };
''',
    }

    # Same snippets for Python (translated)
    PROVIDER_SNIPPETS_PY = {
        "openai": '''
def call_llm():
    import json as _json, urllib.request, os
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key: return {"error": "OPENAI_API_KEY not set. Add it in the Run panel."}
    data = _json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": SYS}, {"role": "user", "content": MSG}],
        "temperature": TEMP, "max_tokens": MAXTOK}).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=data,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=55) as r: res = _json.loads(r.read())
    return {"response": res["choices"][0]["message"]["content"], "model": res.get("model", MODEL),
            "tokens": {"prompt": res.get("usage", {}).get("prompt_tokens"), "completion": res.get("usage", {}).get("completion_tokens")}}
''',
        "anthropic": '''
def call_llm():
    import json as _json, urllib.request, os
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key: return {"error": "ANTHROPIC_API_KEY not set. Add it in the Run panel."}
    data = _json.dumps({"model": MODEL, "system": SYS,
        "messages": [{"role": "user", "content": MSG}],
        "temperature": TEMP, "max_tokens": MAXTOK}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=data,
        headers={"Content-Type": "application/json", "x-api-key": api_key, "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=55) as r: res = _json.loads(r.read())
    return {"response": res["content"][0]["text"], "model": res.get("model", MODEL),
            "tokens": {"prompt": res.get("usage", {}).get("input_tokens"), "completion": res.get("usage", {}).get("output_tokens")}}
''',
        "google": '''
def call_llm():
    import json as _json, urllib.request, os
    api_key = os.environ.get("GOOGLE_API_KEY", "") or os.environ.get("GEMINI_API_KEY", "")
    if not api_key: return {"error": "GOOGLE_API_KEY not set. Add it in the Run panel."}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
    data = _json.dumps({"contents": [{"parts": [{"text": SYS + chr(10)+chr(10)+"User: " + MSG}]}],
        "generationConfig": {"temperature": TEMP, "maxOutputTokens": MAXTOK}}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=55) as r: res = _json.loads(r.read())
    return {"response": res["candidates"][0]["content"]["parts"][0]["text"], "model": MODEL, "tokens": None}
''',
        "zai": '''
def call_llm():
    import json as _json, urllib.request, os
    api_key = os.environ.get("ZAI_API_KEY", "")
    if not api_key: return {"error": "ZAI_API_KEY not set. Add it in the Run panel."}
    data = _json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": SYS}, {"role": "user", "content": MSG}],
        "temperature": TEMP, "max_tokens": MAXTOK}).encode()
    req = urllib.request.Request("https://open.bigmodel.cn/api/paas/v4/chat/completions", data=data,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=55) as r: res = _json.loads(r.read())
    return {"response": res["choices"][0]["message"]["content"], "model": res.get("model", MODEL),
            "tokens": {"prompt": res.get("usage", {}).get("prompt_tokens"), "completion": res.get("usage", {}).get("completion_tokens")}}
''',
        "deepseek": '''
def call_llm():
    import json as _json, urllib.request, os
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key: return {"error": "DEEPSEEK_API_KEY not set. Add it in the Run panel."}
    data = _json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": SYS}, {"role": "user", "content": MSG}],
        "temperature": TEMP, "max_tokens": MAXTOK}).encode()
    req = urllib.request.Request("https://api.deepseek.com/v1/chat/completions", data=data,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=55) as r: res = _json.loads(r.read())
    return {"response": res["choices"][0]["message"]["content"], "model": res.get("model", MODEL),
            "tokens": {"prompt": res.get("usage", {}).get("prompt_tokens"), "completion": res.get("usage", {}).get("completion_tokens")}}
''',
        "fallback": '''
def call_llm():
    return {"response": f"[{PROVIDER}/{MODEL}] No remote LLM configured.\\n\\nSystem: {SYS}\\n\\nUser: {MSG}", "model": PROVIDER + "/" + MODEL, "tokens": None}
''',
    }

    def _get_provider_key(self, provider):
        p = provider.lower()
        if p in ("zai", "z-ai", "glm", "zhipu"): return "zai"
        if p in self.PROVIDER_SNIPPETS: return p
        return "fallback"

    def _openclaw_script(self, provider, model, temp, max_tok, sys_prompt, message, tools):
        pk = self._get_provider_key(provider)
        snippet = self.PROVIDER_SNIPPETS[pk]
        return f'''#!/bin/bash
set -e
echo "[Sandbox] OpenClaw agent starting..."
echo "[Sandbox] Provider: {provider} | Model: {model}"

node << 'NODEEOF'
const SYS = `{sys_prompt}`;
const MSG = `{message}`;
const MODEL = "{model}";
const TEMP = {temp};
const MAXTOK = {max_tok};
const PROVIDER = "{provider}";

async function callLLM() {{
{snippet}
}}

async function main() {{
  try {{
    const result = await callLLM();
    const fs = require("fs");
    fs.writeFileSync("/workspace/output.json", JSON.stringify({{
      status: result.error ? "error" : "ok",
      response: result.response || "",
      error: result.error || null,
      model: result.model || PROVIDER + "/" + MODEL,
      tokens: result.tokens || null,
    }}));
    if (result.error) console.error("LLM Error:", result.error);
    else console.log(result.response);
  }} catch(e) {{
    require("fs").writeFileSync("/workspace/output.json", JSON.stringify({{
      status: "error", response: "", error: e.message
    }}));
    console.error("Error:", e.message);
  }}
}}
main();
NODEEOF
echo "[Sandbox] Done."
'''

    def _python_script(self, runtime, provider, model, temp, max_tok, sys_prompt, message, tools):
        pk = self._get_provider_key(provider)
        snippet = self.PROVIDER_SNIPPETS_PY[pk]
        return f'''#!/bin/bash
set -e
echo "[Sandbox] {runtime} agent starting..."
echo "[Sandbox] Provider: {provider} | Model: {model}"

python3 << 'PYEOF'
import json, sys
SYS = """{sys_prompt}"""
MSG = """{message}"""
MODEL = "{model}"
TEMP = {temp}
MAXTOK = {max_tok}
PROVIDER = "{provider}"

{snippet}

try:
    result = call_llm()
    output = {{
        "status": "error" if result.get("error") else "ok",
        "response": result.get("response", ""),
        "error": result.get("error"),
        "model": result.get("model", PROVIDER + "/" + MODEL),
        "tokens": result.get("tokens"),
    }}
    with open("/workspace/output.json", "w") as f:
        json.dump(output, f)
    if result.get("error"): print(f"LLM Error: {{result['error']}}", file=sys.stderr)
    else: print(result["response"])
except Exception as e:
    with open("/workspace/output.json", "w") as f:
        json.dump({{"status": "error", "response": "", "error": str(e)}}, f)
    print(f"Error: {{e}}", file=sys.stderr)
PYEOF
echo "[Sandbox] Done."
'''

    def _generic_script(self, entry, provider, model, temp, max_tok, sys_prompt, message, tools):
        pk = self._get_provider_key(provider)
        snippet = self.PROVIDER_SNIPPETS_PY[pk]
        return f'''#!/bin/bash
set -e
echo "[Sandbox] Generic agent starting..."
echo "[Sandbox] Entry: {entry} | Provider: {provider} | Model: {model}"

if [ -f "/workspace/agent/{entry}" ]; then
    echo "[Sandbox] Running {entry}..."
    cd /workspace/agent
    python3 {entry} "$INPUT_MESSAGE" 2>/dev/null && exit 0 || echo "[Sandbox] Fallback to LLM..."
fi

echo "[Sandbox] Calling LLM..."
python3 << 'PYEOF'
import json, sys
SYS = """{sys_prompt}"""
MSG = """{message}"""
MODEL = "{model}"
TEMP = {temp}
MAXTOK = {max_tok}
PROVIDER = "{provider}"

{snippet}

try:
    result = call_llm()
    output = {{
        "status": "error" if result.get("error") else "ok",
        "response": result.get("response", ""),
        "model": result.get("model", PROVIDER + "/" + MODEL),
        "tokens": result.get("tokens"),
    }}
    with open("/workspace/output.json", "w") as f:
        json.dump(output, f)
    print(result.get("response", ""))
except Exception as e:
    with open("/workspace/output.json", "w") as f:
        json.dump({{"status": "error", "response": "", "error": str(e)}}, f)
    print(f"Error: {{e}}", file=sys.stderr)
PYEOF
echo "[Sandbox] Done."
'''

    async def _ensure_image(self, image):
        check = subprocess.run(["docker", "image", "inspect", image], capture_output=True)
        if check.returncode != 0:
            subprocess.run(["docker", "pull", image], capture_output=True)


sandbox_runner = SandboxRunner()
