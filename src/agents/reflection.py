"""Reflection Agent - writes daily log and weekly report from memory."""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from src.agents.base import BaseAgent


class ReflectionAgent(BaseAgent):
    """Agent responsible for reflection and progress tracking."""
    
    def __init__(self, memory_store, llm_client):
        super().__init__("Reflection Agent", memory_store, llm_client)
    
    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute reflection agent tasks."""
        query_lower = query.lower()
        
        if "daily" in query_lower or "today" in query_lower:
            return self._create_daily_reflection(context)
        elif "week" in query_lower or "weekly" in query_lower:
            return self._create_weekly_reflection(context)
        elif "progress" in query_lower or "summary" in query_lower:
            return self._get_progress_summary(context)
        else:
            return self._create_daily_reflection(context)
    
    def _create_daily_reflection(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create daily reflection."""
        today = datetime.now().date()
        
        # Gather context from memory
        completed_tasks = self.memory_store.get_tasks(status="completed", limit=20)
        today_tasks = [t for t in completed_tasks if t.get("updated_at") and 
                       datetime.fromisoformat(str(t["updated_at"])).date() == today]
        
        # Get recent notes
        recent_notes = self.memory_store.search_memory(
            f"notes from {today.isoformat()}",
            n_results=5
        )
        
        # Get learning progress
        learning_results = self.memory_store.search_memory(
            "learning progress today",
            n_results=5,
            filter_metadata={"type": "learning"}
        )
        
        prompt = f"""Create a daily reflection based on this information:

Date: {today.isoformat()}

Completed Tasks:
{self._format_tasks(today_tasks)}

Recent Notes/Activities:
{self._format_notes(recent_notes)}

Learning Progress:
{self._format_learning(learning_results)}

Generate a reflection with:
1. What went well today
2. Key accomplishments
3. Challenges faced
4. Lessons learned
5. Gratitude items (2-3)
6. Tomorrow's focus areas

Format as JSON with keys: date, wins, accomplishments, challenges, lessons, gratitude, tomorrow_focus"""

        system_prompt = """You are a thoughtful reflection coach helping someone process their day 
        and plan for tomorrow. Be encouraging and insightful."""

        try:
            reflection = self.llm_client.generate_structured(prompt, system_prompt)
            
            # Store reflection
            reflection_id = self.generate_id("reflection")
            self.memory_store.store_reflection(
                reflection_id=reflection_id,
                date=datetime.now(),
                content=reflection.get("content", str(reflection)),
                reflection_type="daily",
                metadata={"reflection_data": reflection}
            )
            
            return {
                "status": "success",
                "type": "daily",
                "reflection": reflection,
                "reflection_id": reflection_id,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "fallback": self._fallback_daily_reflection(today_tasks)
            }
    
    def _create_weekly_reflection(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create weekly reflection."""
        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())
        
        # Get all daily reflections from the week
        recent_reflections = self.memory_store.get_recent_reflections(reflection_type="daily", limit=7)
        week_reflections = [
            r for r in recent_reflections 
            if datetime.fromisoformat(str(r["date"])).date() >= week_start
        ]
        
        # Get weekly tasks
        all_tasks = self.memory_store.get_tasks(limit=100)
        week_tasks = [
            t for t in all_tasks
            if t.get("created_at") and 
            datetime.fromisoformat(str(t["created_at"])).date() >= week_start
        ]
        
        prompt = f"""Create a weekly reflection for the week of {week_start.isoformat()}:

Daily Reflections Summary:
{self._format_reflections(week_reflections)}

Tasks This Week:
{self._format_tasks(week_tasks)}

Generate a weekly reflection with:
1. Week theme/focus
2. Major accomplishments
3. Key learnings
4. Challenges overcome
5. Progress on goals
6. Areas for improvement
7. Next week priorities

Format as JSON."""

        system_prompt = """You are creating a comprehensive weekly reflection that helps someone 
        see patterns, celebrate wins, and plan strategically."""

        try:
            reflection = self.llm_client.generate_structured(prompt, system_prompt)
            
            reflection_id = self.generate_id("reflection")
            self.memory_store.store_reflection(
                reflection_id=reflection_id,
                date=datetime.now(),
                content=reflection.get("content", str(reflection)),
                reflection_type="weekly",
                metadata={"reflection_data": reflection, "week_start": week_start.isoformat()}
            )
            
            return {
                "status": "success",
                "type": "weekly",
                "reflection": reflection,
                "reflection_id": reflection_id,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _get_progress_summary(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get progress summary."""
        # Get recent reflections
        recent_daily = self.memory_store.get_recent_reflections(reflection_type="daily", limit=7)
        recent_weekly = self.memory_store.get_recent_reflections(reflection_type="weekly", limit=4)
        
        # Get task statistics
        all_tasks = self.memory_store.get_tasks(limit=200)
        completed = len([t for t in all_tasks if t.get("status") == "completed"])
        pending = len([t for t in all_tasks if t.get("status") == "pending"])
        
        return {
            "status": "success",
            "summary": {
                "recent_daily_reflections": len(recent_daily),
                "recent_weekly_reflections": len(recent_weekly),
                "tasks": {
                    "completed": completed,
                    "pending": pending,
                    "total": len(all_tasks)
                }
            },
            "generated_at": datetime.now().isoformat()
        }
    
    def _format_tasks(self, tasks: list) -> str:
        """Format tasks for prompt."""
        if not tasks:
            return "None"
        return "\n".join([f"- {t.get('title', 'Untitled')} ({t.get('priority', 'N/A')})" for t in tasks[:10]])
    
    def _format_notes(self, notes: list) -> str:
        """Format notes for prompt."""
        if not notes:
            return "None"
        return "\n".join([f"- {n.get('document', '')[:100]}..." for n in notes[:5]])
    
    def _format_learning(self, learning: list) -> str:
        """Format learning items for prompt."""
        if not learning:
            return "None"
        return "\n".join([f"- {n.get('document', '')[:100]}..." for n in learning[:5]])
    
    def _format_reflections(self, reflections: list) -> str:
        """Format reflections for prompt."""
        if not reflections:
            return "None"
        return "\n".join([
            f"- {r.get('date')}: {r.get('content', '')[:200]}..."
            for r in reflections
        ])
    
    def _fallback_daily_reflection(self, tasks: list) -> Dict[str, Any]:
        """Fallback reflection if LLM fails."""
        return {
            "date": datetime.now().date().isoformat(),
            "wins": ["Completed planned tasks"] if tasks else ["Started the day"],
            "accomplishments": [t.get("title", "Task") for t in tasks[:3]],
            "challenges": [],
            "lessons": [],
            "gratitude": ["Health", "Family", "Opportunities"],
            "tomorrow_focus": ["Continue important work", "Stay focused"]
        }

