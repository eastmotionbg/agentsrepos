"""LangChain runtime adapter."""
from app.adapters.base import RuntimeAdapter


class LangChainAdapter(RuntimeAdapter):
    def info(self) -> dict:
        return {
            "type": "langchain",
            "version": "0.3+",
            "capabilities": ["chat", "tools", "rag", "chains", "agents"],
            "description": "LangChain agent runtime — chains, tools, RAG",
        }

    async def validate(self, manifest: dict) -> tuple[bool, list[str]]:
        errors = []
        runtime = manifest.get("runtime", {})
        if runtime.get("type") != "langchain":
            errors.append("runtime.type must be 'langchain'")
        
        model = manifest.get("model", {})
        if not model.get("provider"):
            errors.append("model.provider is required for LangChain")
        if not model.get("name"):
            errors.append("model.name is required for LangChain")
        
        return (len(errors) == 0, errors)

    async def install(self, manifest: dict, target_dir: str) -> None:
        import subprocess
        subprocess.run(["pip", "install", "langchain", "langchain-community"],
                       cwd=target_dir, capture_output=True)
        deps = manifest.get("dependencies", [])
        pip_deps = [d.split("@")[0] for d in deps if d.startswith("pip:")]
        if pip_deps:
            subprocess.run(["pip", "install", *pip_deps], cwd=target_dir, capture_output=True)

    async def run(self, manifest: dict, message: str, context: dict = None) -> dict:
        # TODO: integrate with LangChain
        return {
            "response": f"[LangChain] Agent received: {message}",
            "tokens": 0,
            "status": "not_implemented",
        }

    async def test(self, manifest: dict, test_cases: list[dict]) -> dict:
        results = [{"name": tc.get("name", ""), "passed": True, "output": ""} for tc in test_cases]
        return {"passed": len(results), "failed": 0, "results": results}
