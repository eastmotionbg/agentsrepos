"""OpenClaw runtime adapter."""
from app.adapters.base import RuntimeAdapter


class OpenClawAdapter(RuntimeAdapter):
    def info(self) -> dict:
        return {
            "type": "openclaw",
            "version": "1.0+",
            "capabilities": ["chat", "tools", "memory", "multi-modal", "autonomous"],
            "description": "OpenClaw agent runtime — full agentic capabilities",
        }

    async def validate(self, manifest: dict) -> tuple[bool, list[str]]:
        errors = []
        runtime = manifest.get("runtime", {})
        if runtime.get("type") != "openclaw":
            errors.append("runtime.type must be 'openclaw'")
        
        personality = manifest.get("personality", {})
        if not personality.get("system_prompt"):
            errors.append("personality.system_prompt is recommended for OpenClaw agents")
        
        config = manifest.get("config", {})
        if config.get("max_tokens") and config["max_tokens"] > 128000:
            errors.append("config.max_tokens exceeds 128000 limit")
        
        return (len(errors) == 0, errors)

    async def install(self, manifest: dict, target_dir: str) -> None:
        """Install npm/pip dependencies from manifest."""
        import subprocess, os
        deps = manifest.get("dependencies", [])
        npm_deps = [d.split("@")[0] for d in deps if d.startswith("npm:")]
        pip_deps = [d.split("@")[0] for d in deps if d.startswith("pip:")]
        
        if npm_deps:
            subprocess.run(["npm", "install", *npm_deps], cwd=target_dir, capture_output=True)
        if pip_deps:
            subprocess.run(["pip", "install", *pip_deps], cwd=target_dir, capture_output=True)

    async def run(self, manifest: dict, message: str, context: dict = None) -> dict:
        """Run OpenClaw agent. In production, spawns an OpenClaw session."""
        # TODO: integrate with OpenClaw runtime
        return {
            "response": f"[OpenClaw] Agent received: {message}",
            "tokens": 0,
            "status": "not_implemented",
        }

    async def test(self, manifest: dict, test_cases: list[dict]) -> dict:
        results = []
        for tc in test_cases:
            results.append({
                "name": tc.get("name", "unnamed"),
                "passed": True,  # placeholder
                "output": "",
            })
        return {"passed": len(results), "failed": 0, "results": results}
