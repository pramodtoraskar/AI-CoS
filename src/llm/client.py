"""LLM client wrapper supporting Ollama (local) and Claude API."""
from typing import Optional, Dict, Any
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import settings


class LLMClient:
    """LLM client supporting Ollama (local) and Claude API."""
    
    def __init__(self, provider: Optional[str] = None):
        """
        Initialize LLM client.
        
        Args:
            provider: 'ollama' (local) or 'claude' (API). Defaults to settings.
        """
        self.provider = provider or settings.llm_provider
        self._init_client()
    
    def _init_client(self):
        """Initialize the appropriate LLM client."""
        if self.provider == "ollama":
            # Fully local - no API key needed!
            try:
                from langchain_community.llms import Ollama
                self.client = Ollama(
                    model=settings.ollama_model,
                    base_url=settings.ollama_base_url,
                    temperature=0.7
                )
                # Test connection (non-blocking - will fail gracefully on first use if not available)
                # We don't test here to avoid blocking startup
            except ImportError:
                raise ValueError(
                    "langchain-community not installed. "
                    "Install with: pip install langchain-community"
                )
        elif self.provider == "claude":
            # Claude API - requires internet and API key
            if not settings.anthropic_api_key:
                raise ValueError(
                    "ANTHROPIC_API_KEY not set. "
                    "Please set it in your .env file or use Ollama for local use."
                )
            from langchain_anthropic import ChatAnthropic
            self.client = ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=0.7,
                api_key=settings.anthropic_api_key
            )
        else:
            raise ValueError(f"Unknown provider: {self.provider}. Use 'ollama' or 'claude'")
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None,
                 temperature: Optional[float] = None) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Override default temperature
            
        Returns:
            Generated text
        """
        # Handle different client types
        if self.provider == "ollama":
            # Ollama uses simple string prompts
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            # Temporarily override temperature if provided
            original_temp = None
            if temperature is not None and hasattr(self.client, "temperature"):
                original_temp = self.client.temperature
                self.client.temperature = temperature
            
            try:
                response = self.client.invoke(full_prompt)
                return str(response) if response else ""
            except Exception as e:
                error_msg = str(e).lower()
                if "connection" in error_msg or "refused" in error_msg:
                    raise ValueError(
                        f"Ollama is not running. Please start it with: 'ollama serve'\n"
                        f"Or check if it's running on {settings.ollama_base_url}"
                    )
                elif "model" in error_msg and "not found" in error_msg:
                    raise ValueError(
                        f"Model '{settings.ollama_model}' not found. "
                        f"Pull it with: 'ollama pull {settings.ollama_model}'"
                    )
                else:
                    raise
            finally:
                if original_temp is not None:
                    self.client.temperature = original_temp
        else:
            # Claude uses message format
            messages = []
            if system_prompt:
                messages.append(("system", system_prompt))
            messages.append(("human", prompt))
            
            # Temporarily override temperature if provided
            original_temp = None
            if temperature is not None and hasattr(self.client, "temperature"):
                original_temp = self.client.temperature
                self.client.temperature = temperature
            
            try:
                response = self.client.invoke(messages)
                return response.content if hasattr(response, "content") else str(response)
            finally:
                if original_temp is not None:
                    self.client.temperature = original_temp
    
    def generate_structured(self, prompt: str, system_prompt: Optional[str] = None,
                           format_instructions: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate structured output (JSON).
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            format_instructions: Instructions for output format
            
        Returns:
            Parsed JSON response
        """
        import json
        
        full_prompt = prompt
        if format_instructions:
            full_prompt += f"\n\nFormat instructions:\n{format_instructions}"
        
        response = self.generate(full_prompt, system_prompt)
        
        # Try to extract JSON from response
        try:
            # Look for JSON in code blocks
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()
            
            return json.loads(json_str)
        except json.JSONDecodeError:
            # If parsing fails, return as text
            return {"raw_response": response}

