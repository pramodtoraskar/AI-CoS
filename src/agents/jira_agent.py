"""Jira Agent - reads issues, drafts updates, creates sprint briefs."""
from typing import Dict, Any, Optional, List
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import settings
from src.agents.base import BaseAgent


class JiraAgent(BaseAgent):
    """Agent responsible for Jira integration and issue management."""
    
    def __init__(self, memory_store, llm_client):
        super().__init__("Jira Agent", memory_store, llm_client)
        self.jira_client = None
        self._init_jira()
    
    def _init_jira(self):
        """Initialize Jira client if credentials are available."""
        try:
            if settings.jira_server and settings.jira_email and settings.jira_api_token:
                from jira import JIRA
                self.jira_client = JIRA(
                    server=settings.jira_server,
                    basic_auth=(settings.jira_email, settings.jira_api_token)
                )
                self.log("Jira client initialized")
            else:
                self.log("Jira credentials not configured - running in mock mode", "WARNING")
        except Exception as e:
            self.log(f"Failed to initialize Jira client: {e}", "ERROR")
    
    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute Jira agent tasks."""
        query_lower = query.lower()
        
        if "today" in query_lower or "due" in query_lower:
            return self._get_today_issues(context)
        elif "blocked" in query_lower or "blocker" in query_lower:
            return self._get_blocked_issues()
        elif "sprint" in query_lower:
            return self._get_sprint_brief(context)
        elif "update" in query_lower or "comment" in query_lower:
            return self._draft_update(query, context)
        else:
            return self._get_today_issues(context)
    
    def _get_today_issues(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get issues due today."""
        if not self.jira_client:
            return self._mock_issues()
        
        try:
            today = datetime.now().date().isoformat()
            jql = f"assignee = currentUser() AND duedate <= {today} AND status != Done ORDER BY priority DESC"
            issues = self.jira_client.search_issues(jql, maxResults=20)
            
            issue_list = []
            for issue in issues:
                issue_data = {
                    "key": issue.key,
                    "summary": issue.fields.summary,
                    "status": issue.fields.status.name,
                    "priority": issue.fields.priority.name if issue.fields.priority else "None",
                    "due_date": str(issue.fields.duedate) if issue.fields.duedate else None,
                    "url": f"{settings.jira_server}/browse/{issue.key}"
                }
                issue_list.append(issue_data)
                
                # Store in memory
                self.memory_store.store_task(
                    task_id=f"jira_{issue.key}",
                    title=issue.fields.summary,
                    description=f"Jira issue: {issue.key}",
                    priority=self._map_jira_priority(issue.fields.priority),
                    status=issue.fields.status.name.lower(),
                    due_date=datetime.fromisoformat(str(issue.fields.duedate)) if issue.fields.duedate else None,
                    agent_type="jira",
                    metadata={"jira_key": issue.key, "jira_url": issue_data["url"]}
                )
            
            return {
                "status": "success",
                "issues": issue_list,
                "count": len(issue_list),
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "fallback": self._mock_issues()
            }
    
    def _get_blocked_issues(self) -> Dict[str, Any]:
        """Get blocked issues."""
        if not self.jira_client:
            return {"status": "mock", "blocked_issues": []}
        
        try:
            jql = "assignee = currentUser() AND status = 'Blocked' ORDER BY priority DESC"
            issues = self.jira_client.search_issues(jql, maxResults=10)
            
            blocked = []
            for issue in issues:
                blocked.append({
                    "key": issue.key,
                    "summary": issue.fields.summary,
                    "blocker": getattr(issue.fields, 'customfield_10000', 'Unknown')  # Example custom field
                })
            
            return {
                "status": "success",
                "blocked_issues": blocked,
                "count": len(blocked)
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _get_sprint_brief(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate sprint brief."""
        if not self.jira_client:
            return {"status": "mock", "sprint_brief": "Jira not configured"}
        
        try:
            # Get current sprint issues
            jql = "assignee = currentUser() AND sprint in openSprints() ORDER BY priority DESC"
            issues = self.jira_client.search_issues(jql, maxResults=50)
            
            # Categorize issues
            by_status = {}
            for issue in issues:
                status = issue.fields.status.name
                if status not in by_status:
                    by_status[status] = []
                by_status[status].append({
                    "key": issue.key,
                    "summary": issue.fields.summary,
                    "priority": issue.fields.priority.name if issue.fields.priority else "None"
                })
            
            # Generate brief using LLM
            prompt = f"""Create a sprint brief from these issues:

Issues by status:
{self._format_issues_by_status(by_status)}

Generate:
1. Sprint summary
2. Key accomplishments
3. Blockers and risks
4. Recommendations

Format as JSON."""

            brief = self.llm_client.generate_structured(
                prompt,
                system_prompt="You are a project manager creating sprint briefs."
            )
            
            return {
                "status": "success",
                "sprint_brief": brief,
                "issue_count": len(issues)
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _draft_update(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Draft a Jira update/comment."""
        prompt = f"""Based on this query, draft a professional Jira update/comment:

Query: "{query}"

Return JSON with: comment_text, suggested_status (if status change), next_steps"""

        try:
            update = self.llm_client.generate_structured(prompt)
            return {
                "status": "success",
                "draft": update
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _map_jira_priority(self, priority) -> str:
        """Map Jira priority to our priority system."""
        if not priority:
            return "medium"
        
        priority_map = {
            "Highest": "high",
            "High": "high",
            "Medium": "medium",
            "Low": "low",
            "Lowest": "low"
        }
        return priority_map.get(priority.name, "medium")
    
    def _format_issues_by_status(self, by_status: Dict) -> str:
        """Format issues for LLM prompt."""
        result = []
        for status, issues in by_status.items():
            result.append(f"\n{status}:")
            for issue in issues:
                result.append(f"  - {issue['key']}: {issue['summary']} ({issue['priority']})")
        return "\n".join(result)
    
    def _mock_issues(self) -> Dict[str, Any]:
        """Return mock issues when Jira is not configured."""
        return {
            "status": "mock",
            "issues": [
                {
                    "key": "PROJ-123",
                    "summary": "Example: Review PR for feature X",
                    "status": "In Progress",
                    "priority": "High",
                    "due_date": datetime.now().date().isoformat(),
                    "url": "#"
                }
            ],
            "count": 1,
            "note": "Jira not configured - showing mock data"
        }

