"""Learning Agent - tracks AI/ML courses & papers, suggests study slots."""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from src.agents.base import BaseAgent


class LearningAgent(BaseAgent):
    """Agent responsible for learning and knowledge management."""
    
    def __init__(self, memory_store, llm_client):
        super().__init__("Learning Agent", memory_store, llm_client)
    
    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute learning agent tasks."""
        query_lower = query.lower()
        
        if "add" in query_lower or "track" in query_lower or "create" in query_lower:
            return self._add_learning_item(query, context)
        elif "progress" in query_lower or "status" in query_lower:
            return self._get_learning_progress(context)
        elif "suggest" in query_lower or "today" in query_lower:
            return self._suggest_learning_activities(context)
        elif "complete" in query_lower or "finish" in query_lower:
            return self._update_progress(query, context)
        else:
            return self._get_learning_progress(context)
    
    def _add_learning_item(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add a new learning item."""
        prompt = f"""Extract learning item information from: "{query}"

Return JSON with: title, description, type (course/paper/article/book/video), estimated_hours (optional)"""

        try:
            item_data = self.llm_client.generate_structured(prompt)
            
            item_id = self.generate_id("learning")
            item_type = item_data.get("type", "course")
            
            self.memory_store.store_learning_item(
                item_id=item_id,
                title=item_data.get("title", "Untitled Learning Item"),
                description=item_data.get("description", ""),
                item_type=item_type,
                status="in_progress",
                progress=0,
                metadata={"estimated_hours": item_data.get("estimated_hours")}
            )
            
            return {
                "status": "success",
                "item_id": item_id,
                "item": item_data
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _get_learning_progress(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get learning progress summary."""
        # Query learning items from memory (would need to extend memory store)
        # For now, use semantic search
        results = self.memory_store.search_memory(
            "learning courses papers articles in progress",
            n_results=10,
            filter_metadata={"type": "learning"}
        )
        
        # Group by type and status
        by_type = {}
        total_progress = 0
        total_items = 0
        
        for result in results:
            metadata = result.get("metadata", {})
            item_type = metadata.get("item_type", "unknown")
            status = metadata.get("status", "unknown")
            progress = metadata.get("progress", 0)
            
            if item_type not in by_type:
                by_type[item_type] = {"items": [], "total": 0, "completed": 0}
            
            by_type[item_type]["items"].append({
                "title": result.get("document", "").split("\n")[0] if result.get("document") else "Unknown",
                "status": status,
                "progress": progress
            })
            by_type[item_type]["total"] += 1
            total_progress += progress
            total_items += 1
        
        avg_progress = total_progress / total_items if total_items > 0 else 0
        
        return {
            "status": "success",
            "summary": {
                "total_items": total_items,
                "average_progress": round(avg_progress, 1),
                "by_type": by_type
            },
            "generated_at": datetime.now().isoformat()
        }
    
    def _suggest_learning_activities(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Suggest learning activities for today."""
        # Get in-progress items
        results = self.memory_store.search_memory(
            "learning items in progress courses papers",
            n_results=10,
            filter_metadata={"type": "learning", "status": "in_progress"}
        )
        
        # Get available time slots (would integrate with calendar)
        available_time = context.get("available_time", "evening") if context else "evening"
        
        prompt = f"""Based on these learning items, suggest what to study today:

Learning Items:
{self._format_learning_items(results)}

Available time: {available_time}

Suggest:
1. Top 2-3 items to focus on today
2. Time allocation for each
3. Specific actions (e.g., "Complete Module 3", "Read paper sections 1-2")

Format as JSON with: suggestions (list), time_allocation (dict), actions (list)"""

        try:
            suggestions = self.llm_client.generate_structured(
                prompt,
                system_prompt="You are a learning coach helping optimize study time."
            )
            
            return {
                "status": "success",
                "suggestions": suggestions,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "fallback": {
                    "suggestions": [
                        {"item": "Continue current course", "time": "30 minutes"},
                        {"item": "Review notes", "time": "15 minutes"}
                    ]
                }
            }
    
    def _update_progress(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Update progress on a learning item."""
        prompt = f"""Extract progress update from: "{query}"

Return JSON with: item_title (or identifier), progress_percentage (0-100), notes (optional)"""

        try:
            update_data = self.llm_client.generate_structured(prompt)
            
            # Find matching item and update (would need to extend memory store)
            # For now, return the update data
            
            return {
                "status": "success",
                "update": update_data,
                "message": "Progress updated (implementation needed for full persistence)"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _format_learning_items(self, results: list) -> str:
        """Format learning items for prompt."""
        items = []
        for result in results:
            metadata = result.get("metadata", {})
            doc = result.get("document", "")
            title = doc.split("\n")[0] if doc else "Unknown"
            items.append(f"- {title} ({metadata.get('item_type', 'unknown')}, {metadata.get('progress', 0)}% complete)")
        return "\n".join(items) if items else "No active learning items"

