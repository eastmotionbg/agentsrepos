"""Runtime adapter base class."""
from abc import ABC, abstractmethod
from typing import Any


class RuntimeAdapter(ABC):
    """Common interface for all runtime adapters."""
    
    @abstractmethod
    def info(self) -> dict:
        """Return runtime info: name, version, capabilities, description."""
        ...
    
    @abstractmethod
    async def validate(self, manifest: dict) -> tuple[bool, list[str]]:
        """
        Validate manifest for this runtime.
        Returns (is_valid, list_of_errors).
        """
        ...
    
    @abstractmethod
    async def install(self, manifest: dict, target_dir: str) -> None:
        """Install agent dependencies."""
        ...
    
    @abstractmethod
    async def run(self, manifest: dict, message: str, context: dict = None) -> dict:
        """
        Run agent with input message.
        Returns {response: str, tokens: int, ...}
        """
        ...
    
    @abstractmethod
    async def test(self, manifest: dict, test_cases: list[dict]) -> dict:
        """
        Run test suite.
        Returns {passed: int, failed: int, results: [...]}
        """
        ...
