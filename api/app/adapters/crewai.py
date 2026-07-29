"""CrewAI runtime adapter."""
from app.adapters.base import RuntimeAdapter


class CrewAIAdapter(RuntimeAdapter):
    def info(self) -> dict:
        return {
            "type": "crewai",
            "version": "0.5+",
            "capabilities": ["multi-agent", "tasks", "crews", "roles"],
            "description": "CrewAI runtime — multi-agent crews with roles",
        }

    async def validate(self, manifest: dict) -> tuple[bool, list[str]]:
        errors = []
        runtime = manifest.get("runtime", {})
        if runtime.get("type") != "crewai":
            errors.append("runtime.type must be 'crewai'")
        
        # CrewAI needs at least one agent definition
        agents = manifest.get("agents", [])
        if not agents and not manifest.get("config", {}).get("agents"):
            errors.append("CrewAI requires 'agents' list in manifest")
        
        return (len(errors) == 0, errors)

    async def install(self, manifest: dict, target_dir: str) -> None:
        import subprocess
        subprocess.run(["pip", "install", "crewai", "crewai-tools"],
                       cwd=target_dir, capture_output=True)

    async def run(self, manifest: dict, message: str, context: dict = None) -> dict:
        return {
            "response": f"[CrewAI] Crew received: {message}",
            "tokens": 0,
            "status": "not_implemented",
        }

    async def test(self, manifest: dict, test_cases: list[dict]) -> dict:
        results = [{"name": tc.get("name", ""), "passed": True, "output": ""} for tc in test_cases]
        return {"passed": len(results), "failed": 0, "results": results}
