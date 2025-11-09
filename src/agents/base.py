"""Base agent class for AI-CoS agents."""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import uuid


class BaseAgent(ABC):
    """Base class for all AI-CoS agents."""
    
    def __init__(self, name: str, memory_store, llm_client=None):
        """
        Initialize base agent.
        
        Args:
            name: Agent name
            memory_store: MemoryStore instance
            llm_client: Optional LLM client for agent-specific operations
        """
        self.name = name
        self.memory_store = memory_store
        self.llm_client = llm_client
        self.id = str(uuid.uuid4())
    
    @abstractmethod
    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute agent's main function.
        
        Args:
            query: User query or instruction
            context: Additional context from orchestrator
            
        Returns:
            Dictionary with agent response and metadata
        """
        pass
    
    def generate_id(self, prefix: str = "") -> str:
        """Generate a unique ID with optional prefix."""
        return f"{prefix}_{uuid.uuid4()}" if prefix else str(uuid.uuid4())
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message (can be extended with proper logging)."""
        timestamp = datetime.now().isoformat()
        print(f"[{timestamp}] [{level}] [{self.name}] {message}")

