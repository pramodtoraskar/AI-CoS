"""AI-CoS Orchestrator - coordinates all agents."""
from typing import Dict, Any, Optional, List
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.memory.store import MemoryStore
from src.llm.client import LLMClient
from src.agents.base import BaseAgent


class Orchestrator:
    """Main orchestrator that coordinates all AI-CoS agents."""
    
    def __init__(self, llm_provider: Optional[str] = None):
        """
        Initialize orchestrator with memory and LLM.
        
        Args:
            llm_provider: 'ollama' or 'claude'. Defaults to settings.
        """
        self.memory_store = MemoryStore()
        self.llm_client = LLMClient(provider=llm_provider)
        self.llm_provider = llm_provider or self.llm_client.provider
        self.agents: Dict[str, BaseAgent] = {}
        self._register_agents()
    
    def _register_agents(self):
        """Register all available agents."""
        from src.agents.planner import PlannerAgent
        from src.agents.jira_agent import JiraAgent
        from src.agents.learning import LearningAgent
        from src.agents.meeting import MeetingAgent
        from src.agents.reflection import ReflectionAgent
        
        # Initialize agents
        self.agents["planner"] = PlannerAgent(self.memory_store, self.llm_client)
        self.agents["jira"] = JiraAgent(self.memory_store, self.llm_client)
        self.agents["learning"] = LearningAgent(self.memory_store, self.llm_client)
        self.agents["meeting"] = MeetingAgent(self.memory_store, self.llm_client)
        self.agents["reflection"] = ReflectionAgent(self.memory_store, self.llm_client)
    
    def route_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Route a query to the appropriate agent(s).
        
        Args:
            query: User query
            context: Additional context
            
        Returns:
            Response from agent(s)
        """
        # Simple routing logic - can be enhanced with LLM-based routing
        query_lower = query.lower()
        
        # Determine which agent(s) to use
        selected_agents = []
        
        if any(keyword in query_lower for keyword in ["plan", "schedule", "priority", "focus", "today"]):
            selected_agents.append("planner")
        
        if any(keyword in query_lower for keyword in ["jira", "ticket", "issue", "sprint"]):
            selected_agents.append("jira")
        
        if any(keyword in query_lower for keyword in ["learn", "course", "study", "reading"]):
            selected_agents.append("learning")
        
        if any(keyword in query_lower for keyword in ["meeting", "notes", "summary"]):
            selected_agents.append("meeting")
        
        if any(keyword in query_lower for keyword in ["reflect", "review", "summary", "week"]):
            selected_agents.append("reflection")
        
        # Default to planner if no specific agent identified
        if not selected_agents:
            selected_agents = ["planner"]
        
        # Execute with selected agents
        results = {}
        for agent_name in selected_agents:
            if agent_name in self.agents:
                try:
                    results[agent_name] = self.agents[agent_name].execute(query, context)
                except Exception as e:
                    results[agent_name] = {
                        "error": str(e),
                        "status": "failed"
                    }
        
        return {
            "query": query,
            "agents_used": selected_agents,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_morning_brief(self) -> Dict[str, Any]:
        """Generate morning brief combining all relevant information."""
        context = {
            "time": "morning",
            "date": datetime.now().date().isoformat()
        }
        
        # Get planner's daily focus
        planner_result = self.agents["planner"].execute("Generate today's focus and priorities", context)
        
        # Get Jira issues
        jira_result = self.agents["jira"].execute("Get today's issues and blockers", context)
        
        # Get learning suggestions
        learning_result = self.agents["learning"].execute("Suggest today's learning activities", context)
        
        # Compile brief
        brief = {
            "date": datetime.now().date().isoformat(),
            "planner": planner_result,
            "jira": jira_result,
            "learning": learning_result,
            "generated_at": datetime.now().isoformat()
        }
        
        return brief
    
    def get_evening_summary(self) -> Dict[str, Any]:
        """Generate evening summary of the day."""
        context = {
            "time": "evening",
            "date": datetime.now().date().isoformat()
        }
        
        # Get reflection
        reflection_result = self.agents["reflection"].execute("Create daily reflection", context)
        
        # Get completed tasks
        completed_tasks = self.memory_store.get_tasks(status="completed", limit=20)
        
        # Get learning progress
        learning_result = self.agents["learning"].execute("Summarize today's learning progress", context)
        
        summary = {
            "date": datetime.now().date().isoformat(),
            "reflection": reflection_result,
            "completed_tasks": completed_tasks,
            "learning": learning_result,
            "generated_at": datetime.now().isoformat()
        }
        
        return summary
    
    def close(self):
        """Clean up resources."""
        self.memory_store.close()

