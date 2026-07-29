"""Runtime adapter registry."""
from app.adapters.base import RuntimeAdapter
from app.adapters.openclaw import OpenClawAdapter
from app.adapters.langchain import LangChainAdapter
from app.adapters.crewai import CrewAIAdapter
from app.adapters.autogen import AutoGenAdapter
from app.adapters.generic import GenericAdapter


# Registry of all adapters
_adapters: dict[str, RuntimeAdapter] = {
    "openclaw": OpenClawAdapter(),
    "langchain": LangChainAdapter(),
    "crewai": CrewAIAdapter(),
    "autogen": AutoGenAdapter(),
    "generic": GenericAdapter(),
}


def get_adapter(runtime: str) -> RuntimeAdapter | None:
    """Get adapter by runtime type."""
    return _adapters.get(runtime)


def list_runtimes() -> list[dict]:
    """List all supported runtimes."""
    return [adapter.info() for adapter in _adapters.values()]
