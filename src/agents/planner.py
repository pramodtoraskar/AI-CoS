"""Planner Agent - handles 7-day planning, time-boxing, priority matrix."""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import json
from src.agents.base import BaseAgent


class PlannerAgent(BaseAgent):
    """Agent responsible for planning and prioritization."""
    
    def __init__(self, memory_store, llm_client):
        super().__init__("Planner Agent", memory_store, llm_client)
    
    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute planner agent tasks."""
        query_lower = query.lower()
        
        if "today" in query_lower or "focus" in query_lower or "priority" in query_lower:
            return self._generate_daily_focus(context)
        elif "week" in query_lower or "7-day" in query_lower:
            return self._generate_weekly_plan(context)
        elif "create" in query_lower or "add" in query_lower:
            return self._create_task(query, context)
        else:
            return self._generate_daily_focus(context)
    
    def _generate_daily_focus(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate today's focus and top priorities."""
        # Get existing tasks
        all_tasks = self.memory_store.get_tasks(status="pending", limit=50)
        
        # Get context from memory
        recent_reflections = self.memory_store.get_recent_reflections(limit=3)
        
        # Build prompt for LLM
        tasks_summary = "\n".join([
            f"- {t['title']} (Priority: {t['priority']}, Due: {t.get('due_date', 'N/A')})"
            for t in all_tasks[:10]
        ])
        
        prompt = f"""As a planning assistant, analyze the following tasks and generate today's focus:

Current Tasks:
{tasks_summary}

Generate:
1. Top 3 priorities for today
2. Time-boxed schedule (morning, afternoon, evening)
3. Any blockers or dependencies
4. Energy level recommendations

Format as JSON with keys: priorities, schedule, blockers, energy_tips"""

        system_prompt = """You are an expert planning assistant helping a Principal Engineer 
balance work, learning, and personal life. Provide practical, actionable daily plans."""

        try:
            result = self.llm_client.generate_structured(
                prompt,
                system_prompt,
                format_instructions="Return valid JSON with keys: priorities (list), schedule (dict), blockers (list), energy_tips (list)"
            )
            
            # Store the plan
            plan_id = self.generate_id("plan")
            self.memory_store.store_note(
                note_id=plan_id,
                content=json.dumps(result),
                source="planner_agent",
                agent_type="planner",
                metadata={"type": "daily_plan", "date": datetime.now().date().isoformat()}
            )
            
            return {
                "status": "success",
                "type": "daily_focus",
                "plan": result,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "fallback": self._fallback_daily_plan(all_tasks)
            }
    
    def _generate_weekly_plan(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate 7-day plan."""
        all_tasks = self.memory_store.get_tasks(status="pending", limit=100)
        
        prompt = f"""Create a 7-day plan based on these tasks:

Tasks:
{json.dumps([{'title': t['title'], 'priority': t['priority'], 'due_date': str(t.get('due_date', ''))} for t in all_tasks], indent=2)}

Generate a weekly plan with:
1. Goals for each day
2. Weekly theme/focus
3. Buffer time for unexpected items
4. Learning time allocation

Format as JSON with: weekly_theme, daily_goals (list of 7 days), buffer_time, learning_allocation"""

        system_prompt = """You are a strategic planning assistant creating weekly execution plans."""

        try:
            result = self.llm_client.generate_structured(prompt, system_prompt)
            
            return {
                "status": "success",
                "type": "weekly_plan",
                "plan": result,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _create_task(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create a new task from query."""
        prompt = f"""Extract task information from this query: "{query}"

Return JSON with: title, description, priority (high/medium/low), due_date (ISO format or null)"""

        try:
            task_data = self.llm_client.generate_structured(prompt)
            
            task_id = self.generate_id("task")
            due_date = None
            if task_data.get("due_date"):
                try:
                    due_date = datetime.fromisoformat(task_data["due_date"])
                except:
                    pass
            
            self.memory_store.store_task(
                task_id=task_id,
                title=task_data.get("title", "Untitled Task"),
                description=task_data.get("description", ""),
                priority=task_data.get("priority", "medium"),
                status="pending",
                due_date=due_date,
                agent_type="planner"
            )
            
            return {
                "status": "success",
                "task_id": task_id,
                "task": task_data
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _fallback_daily_plan(self, tasks: list) -> Dict[str, Any]:
        """Fallback plan if LLM fails."""
        high_priority = [t for t in tasks if t.get("priority") == "high"][:3]
        
        return {
            "priorities": [{"task": t["title"], "reason": "High priority"} for t in high_priority],
            "schedule": {
                "morning": "Focus on high-priority tasks",
                "afternoon": "Meetings and collaboration",
                "evening": "Learning and reflection"
            },
            "blockers": [],
            "energy_tips": ["Take breaks every 90 minutes", "Stay hydrated"]
        }

