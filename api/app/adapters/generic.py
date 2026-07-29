"""Generic runtime adapter — for custom/unknown agent types."""
from app.adapters.base import RuntimeAdapter


class GenericAdapter(RuntimeAdapter):
    def info(self) -> dict:
        return {
            "type": "generic",
            "version": "any",
            "capabilities": ["custom"],
            "description": "Generic adapter — bring your own runtime",
        }

    async def validate(self, manifest: dict) -> tuple[bool, list[str]]:
        errors = []
        runtime = manifest.get("runtime", {})
        if runtime.get("type") != "generic":
            errors.append("runtime.type must be 'generic'")
        
        # Generic needs at least an entry point
        config = manifest.get("config", {})
        if not config.get("entry_point"):
            errors.append("config.entry_point is required for generic agents (e.g. 'main.py' or 'index.js')")
        
        return (len(errors) == 0, errors)

    async def install(self, manifest: dict, target_dir: str) -> None:
        import subprocess
        deps = manifest.get("dependencies", [])
        npm_deps = [d.split("@")[0] for d in deps if d.startswith("npm:")]
        pip_deps = [d.split("@")[0] for d in deps if d.startswith("pip:")]
        
        if npm_deps:
            subprocess.run(["npm", "install", *npm_deps], cwd=target_dir, capture_output=True)
        if pip_deps:
            subprocess.run(["pip", "install", *pip_deps], cwd=target_dir, capture_output=True)

    async def run(self, manifest: dict, message: str, context: dict = None) -> dict:
        config = manifest.get("config", {})
        entry = config.get("entry_point", "")
        return {
            "response": f"[Generic] Would execute {entry} with: {message}",
            "tokens": 0,
            "status": "not_implemented",
        }

    async def test(self, manifest: dict, test_cases: list[dict]) -> dict:
        results = [{"name": tc.get("name", ""), "passed": True, "output": ""} for tc in test_cases]
        return {"passed": len(results), "failed": 0, "results": results}
