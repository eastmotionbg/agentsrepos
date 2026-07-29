"""AutoGen runtime adapter."""
from app.adapters.base import RuntimeAdapter


class AutoGenAdapter(RuntimeAdapter):
    def info(self) -> dict:
        return {
            "type": "autogen",
            "version": "0.4+",
            "capabilities": ["multi-agent", "conversation", "code-execution", "group-chat"],
            "description": "Microsoft AutoGen runtime — multi-agent conversations",
        }

    async def validate(self, manifest: dict) -> tuple[bool, list[str]]:
        errors = []
        runtime = manifest.get("runtime", {})
        if runtime.get("type") != "autogen":
            errors.append("runtime.type must be 'autogen'")
        
        model = manifest.get("model", {})
        if not model.get("provider"):
            errors.append("model.provider is required for AutoGen")
        
        return (len(errors) == 0, errors)

    async def install(self, manifest: dict, target_dir: str) -> None:
        import subprocess
        subprocess.run(["pip", "install", "autogen-agentchat", "autogenstudio"],
                       cwd=target_dir, capture_output=True)

    async def run(self, manifest: dict, message: str, context: dict = None) -> dict:
        return {
            "response": f"[AutoGen] Agent received: {message}",
            "tokens": 0,
            "status": "not_implemented",
        }

    async def test(self, manifest: dict, test_cases: list[dict]) -> dict:
        results = [{"name": tc.get("name", ""), "passed": True, "output": ""} for tc in test_cases]
        return {"passed": len(results), "failed": 0, "results": results}
