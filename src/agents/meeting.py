"""Meeting Agent - captures notes, actions, sends summaries."""
from typing import Dict, Any, Optional
from datetime import datetime
from src.agents.base import BaseAgent


class MeetingAgent(BaseAgent):
    """Agent responsible for meeting notes and summaries."""
    
    def __init__(self, memory_store, llm_client):
        super().__init__("Meeting Agent", memory_store, llm_client)
        self.slack_client = None
        self._init_slack()
    
    def _init_slack(self):
        """Initialize Slack client if available."""
        try:
            from config import settings
            if settings.slack_bot_token:
                from slack_sdk import WebClient
                self.slack_client = WebClient(token=settings.slack_bot_token)
                self.log("Slack client initialized")
        except Exception as e:
            self.log(f"Slack not configured: {e}", "WARNING")
    
    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute meeting agent tasks."""
        query_lower = query.lower()
        
        if "note" in query_lower or "summary" in query_lower or "meeting" in query_lower:
            return self._process_meeting_notes(query, context)
        elif "action" in query_lower or "todo" in query_lower:
            return self._extract_actions(query, context)
        elif "send" in query_lower or "share" in query_lower:
            return self._send_summary(query, context)
        else:
            return self._process_meeting_notes(query, context)
    
    def _process_meeting_notes(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process raw meeting notes into structured format."""
        prompt = f"""Process these meeting notes into a structured summary:

Notes:
{query}

Extract:
1. Meeting title/subject
2. Key discussion points (bulleted list)
3. Decisions made
4. Action items (with owners if mentioned)
5. Next steps
6. Follow-up items

Format as JSON with keys: title, discussion_points, decisions, action_items, next_steps, follow_ups"""

        system_prompt = """You are an expert at processing meeting notes into clear, actionable summaries."""

        try:
            summary = self.llm_client.generate_structured(prompt, system_prompt)
            
            # Store in memory
            note_id = self.generate_id("meeting")
            self.memory_store.store_note(
                note_id=note_id,
                content=query,
                source=summary.get("title", "Meeting"),
                agent_type="meeting",
                metadata={
                    "summary": summary,
                    "date": datetime.now().date().isoformat()
                }
            )
            
            # Extract and store action items as tasks
            for action in summary.get("action_items", []):
                if isinstance(action, dict):
                    task_title = action.get("item", action.get("action", "Action item"))
                    owner = action.get("owner", "Unassigned")
                else:
                    task_title = str(action)
                    owner = "Unassigned"
                
                self.memory_store.store_task(
                    task_id=self.generate_id("action"),
                    title=task_title,
                    description=f"From meeting: {summary.get('title', 'Meeting')}",
                    priority="medium",
                    status="pending",
                    agent_type="meeting",
                    metadata={"owner": owner, "meeting_note_id": note_id}
                )
            
            return {
                "status": "success",
                "summary": summary,
                "note_id": note_id,
                "action_items_created": len(summary.get("action_items", []))
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _extract_actions(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extract action items from text."""
        prompt = f"""Extract action items from this text:

{query}

Return JSON with: action_items (list of objects with: item, owner if mentioned, due_date if mentioned, priority)"""

        try:
            result = self.llm_client.generate_structured(prompt)
            return {
                "status": "success",
                "action_items": result.get("action_items", [])
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _send_summary(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send meeting summary to Slack."""
        if not self.slack_client:
            return {
                "status": "error",
                "error": "Slack not configured"
            }
        
        try:
            from config import settings
            
            # Get the most recent meeting note
            # For now, use the query as summary
            summary_text = self._format_summary_for_slack(query)
            
            if settings.slack_channel_id:
                response = self.slack_client.chat_postMessage(
                    channel=settings.slack_channel_id,
                    text=summary_text
                )
                
                return {
                    "status": "success",
                    "message_ts": response["ts"],
                    "channel": settings.slack_channel_id
                }
            else:
                return {
                    "status": "error",
                    "error": "Slack channel ID not configured"
                }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _format_summary_for_slack(self, summary: str) -> str:
        """Format summary for Slack message."""
        # If it's already structured JSON, format nicely
        try:
            import json
            if isinstance(summary, str) and summary.strip().startswith("{"):
                data = json.loads(summary)
                lines = [f"*{data.get('title', 'Meeting Summary')}*"]
                
                if data.get("discussion_points"):
                    lines.append("\n*Key Points:*")
                    for point in data["discussion_points"]:
                        lines.append(f"• {point}")
                
                if data.get("action_items"):
                    lines.append("\n*Action Items:*")
                    for action in data["action_items"]:
                        if isinstance(action, dict):
                            lines.append(f"• {action.get('item', action.get('action', ''))}")
                        else:
                            lines.append(f"• {action}")
                
                return "\n".join(lines)
        except:
            pass
        
        return summary

