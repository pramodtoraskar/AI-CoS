"""Terminal UI for AI-CoS using Rich."""
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
import json

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from prompt_toolkit import prompt as pt_prompt
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

sys.path.insert(0, str(Path(__file__).parent))
from src.orchestrator import Orchestrator

console = Console()


class AI_CoS_TUI:
    """Terminal User Interface for AI-CoS."""
    
    def __init__(self, llm_provider: Optional[str] = None):
        """
        Initialize TUI.
        
        Args:
            llm_provider: 'ollama' or 'claude'. Defaults to settings.
        """
        self.orchestrator = Orchestrator(llm_provider=llm_provider)
        self.llm_provider = llm_provider or self.orchestrator.llm_provider
        self.history_path = Path.home() / ".ai_cos_history"
        self.history = FileHistory(str(self.history_path))
    
    def show_banner(self):
        """Display welcome banner."""
        banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║              🧠 AI-CoS v1 (Local Edition)                ║
║         Your Personal AI Chief-of-Staff                   ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """
        console.print(Panel(banner, border_style="blue", title="Welcome"))
        console.print(f"[dim]Using LLM Provider: {self.llm_provider.upper()}[/dim]\n")
    
    def show_menu(self):
        """Display main menu."""
        menu = """
[bold cyan]Commands:[/bold cyan]

  [bold]chat[/bold] <query>        - Chat with AI-CoS
  [bold]brief[/bold]               - Generate morning brief
  [bold]summary[/bold]             - Generate evening summary
  [bold]tasks[/bold]               - List all tasks
  [bold]learning[/bold]            - View learning progress
  [bold]reflect[/bold]             - Create daily reflection
  [bold]help[/bold]                - Show this menu
  [bold]quit[/bold] / [bold]exit[/bold]         - Exit AI-CoS

[dim]Tip: Type 'chat' followed by your question, or use commands above[/dim]
        """
        console.print(Panel(menu, border_style="green", title="Main Menu"))
    
    def format_response(self, response: dict) -> str:
        """Format agent response for display."""
        output = []
        
        for agent_name, result in response.get("results", {}).items():
            output.append(f"\n[bold cyan]┌─ {agent_name.upper()} Agent[/bold cyan]")
            
            if result.get("status") == "success":
                output.append("[green]✓ Success[/green]")
                
                # Format based on agent type
                if "plan" in result:
                    plan = result["plan"]
                    if isinstance(plan, dict):
                        if plan.get("priorities"):
                            output.append("\n[bold]Priorities:[/bold]")
                            for i, p in enumerate(plan["priorities"][:3], 1):
                                if isinstance(p, dict):
                                    output.append(f"  {i}. {p.get('task', p.get('item', str(p)))}")
                                else:
                                    output.append(f"  {i}. {p}")
                
                if "issues" in result:
                    output.append(f"\n[bold]Jira Issues:[/bold] {result.get('count', 0)}")
                    for issue in result["issues"][:5]:
                        output.append(f"  • {issue.get('key')}: {issue.get('summary')}")
                
                if "suggestions" in result:
                    suggestions = result["suggestions"]
                    if isinstance(suggestions, dict):
                        output.append("\n[bold]Suggestions:[/bold]")
                        for item in suggestions.get("suggestions", [])[:3]:
                            if isinstance(item, dict):
                                output.append(f"  • {item.get('item', item.get('title', str(item)))}")
                            else:
                                output.append(f"  • {item}")
                
                if "reflection" in result:
                    reflection = result["reflection"]
                    if isinstance(reflection, dict):
                        if reflection.get("wins"):
                            output.append("\n[bold]What Went Well:[/bold]")
                            for win in reflection["wins"][:3]:
                                output.append(f"  ✓ {win}")
                        if reflection.get("accomplishments"):
                            output.append("\n[bold]Accomplishments:[/bold]")
                            for acc in reflection["accomplishments"][:3]:
                                output.append(f"  • {acc}")
            else:
                output.append(f"[red]✗ Error: {result.get('error', 'Unknown error')}[/red]")
            
            output.append("[dim]└─[/dim]")
        
        return "\n".join(output)
    
    def show_tasks(self):
        """Display tasks in a table."""
        tasks = self.orchestrator.memory_store.get_tasks(limit=50)
        
        if not tasks:
            console.print("[yellow]No tasks found.[/yellow]")
            return
        
        table = Table(title="📋 Tasks", show_header=True, header_style="bold magenta")
        table.add_column("Title", style="cyan", no_wrap=False)
        table.add_column("Status", justify="center")
        table.add_column("Priority", justify="center")
        table.add_column("Agent", style="dim")
        
        for task in tasks[:20]:  # Show top 20
            status_style = {
                "completed": "green",
                "pending": "yellow",
                "in_progress": "blue"
            }.get(task.get("status", "").lower(), "white")
            
            priority_style = {
                "high": "red",
                "medium": "yellow",
                "low": "green"
            }.get(task.get("priority", "").lower(), "white")
            
            table.add_row(
                task.get("title", "Untitled")[:50],
                f"[{status_style}]{task.get('status', 'N/A')}[/{status_style}]",
                f"[{priority_style}]{task.get('priority', 'N/A')}[/{priority_style}]",
                task.get("agent_type", "N/A")
            )
        
        console.print(table)
        console.print(f"\n[dim]Showing {min(len(tasks), 20)} of {len(tasks)} tasks[/dim]")
    
    def show_learning(self):
        """Display learning progress."""
        result = self.orchestrator.agents["learning"].execute("Get learning progress")
        
        if result.get("status") == "success":
            summary = result.get("summary", {})
            
            console.print(Panel(
                f"[bold]Total Items:[/bold] {summary.get('total_items', 0)}\n"
                f"[bold]Average Progress:[/bold] {summary.get('average_progress', 0):.1f}%",
                title="📚 Learning Progress",
                border_style="blue"
            ))
            
            if summary.get("by_type"):
                table = Table(title="By Type", show_header=True)
                table.add_column("Type")
                table.add_column("Items", justify="center")
                
                for item_type, data in summary["by_type"].items():
                    table.add_row(item_type, str(data.get("total", 0)))
                
                console.print(table)
        else:
            console.print(f"[red]Error: {result.get('error')}[/red]")
    
    def run(self):
        """Run the TUI main loop."""
        self.show_banner()
        self.show_menu()
        
        console.print("\n[bold green]AI-CoS is ready! Type 'help' for commands.[/bold green]\n")
        
        while True:
            try:
                # Get user input with history
                user_input = pt_prompt(
                    "🤖 AI-CoS > ",
                    history=self.history,
                    auto_suggest=AutoSuggestFromHistory()
                ).strip()
                
                if not user_input:
                    continue
                
                command = user_input.lower().split()[0] if user_input.split() else ""
                query = " ".join(user_input.split()[1:]) if len(user_input.split()) > 1 else ""
                
                if command in ["quit", "exit", "q"]:
                    console.print("\n[bold yellow]Goodbye! 👋[/bold yellow]")
                    break
                
                elif command == "help":
                    self.show_menu()
                
                elif command == "chat":
                    if not query:
                        query = Prompt.ask("What would you like to ask?")
                    
                    with console.status("[bold green]Thinking...", spinner="dots"):
                        response = self.orchestrator.route_query(query)
                    
                    console.print(self.format_response(response))
                
                elif command == "brief":
                    with console.status("[bold green]Generating morning brief...", spinner="dots"):
                        brief = self.orchestrator.get_morning_brief()
                    
                    console.print(Panel(
                        f"[bold]Date:[/bold] {brief.get('date')}\n"
                        f"[bold]Generated:[/bold] {brief.get('generated_at', '')[:19]}",
                        title="🌅 Morning Brief",
                        border_style="yellow"
                    ))
                    
                    if brief.get("planner"):
                        planner = brief["planner"]
                        if planner.get("status") == "success" and planner.get("plan"):
                            plan = planner["plan"]
                            if isinstance(plan, dict) and plan.get("priorities"):
                                console.print("\n[bold]Top Priorities:[/bold]")
                                for i, p in enumerate(plan["priorities"][:3], 1):
                                    console.print(f"  {i}. {p}")
                
                elif command == "summary":
                    with console.status("[bold green]Generating evening summary...", spinner="dots"):
                        summary = self.orchestrator.get_evening_summary()
                    
                    console.print(Panel(
                        f"[bold]Date:[/bold] {summary.get('date')}",
                        title="🌙 Evening Summary",
                        border_style="blue"
                    ))
                    
                    if summary.get("reflection"):
                        reflection = summary["reflection"]
                        if reflection.get("status") == "success":
                            refl_data = reflection.get("reflection", {})
                            if isinstance(refl_data, dict):
                                if refl_data.get("wins"):
                                    console.print("\n[bold green]What Went Well:[/bold green]")
                                    for win in refl_data["wins"][:3]:
                                        console.print(f"  ✓ {win}")
                
                elif command == "tasks":
                    self.show_tasks()
                
                elif command == "learning":
                    self.show_learning()
                
                elif command == "reflect":
                    with console.status("[bold green]Creating reflection...", spinner="dots"):
                        result = self.orchestrator.agents["reflection"].execute("Create daily reflection")
                    
                    if result.get("status") == "success":
                        reflection = result.get("reflection", {})
                        if isinstance(reflection, dict):
                            console.print(Panel(
                                json.dumps(reflection, indent=2, default=str),
                                title="💭 Daily Reflection",
                                border_style="magenta"
                            ))
                    else:
                        console.print(f"[red]Error: {result.get('error')}[/red]")
                
                else:
                    # Treat as chat query
                    with console.status("[bold green]Thinking...", spinner="dots"):
                        response = self.orchestrator.route_query(user_input)
                    
                    console.print(self.format_response(response))
                
                console.print()  # Blank line for readability
                
            except KeyboardInterrupt:
                console.print("\n\n[bold yellow]Interrupted. Type 'quit' to exit.[/bold yellow]\n")
            except Exception as e:
                console.print(f"\n[red]Error: {e}[/red]\n")
        
        self.orchestrator.close()


def main():
    """Main entry point."""
    try:
        tui = AI_CoS_TUI()
        tui.run()
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Goodbye! 👋[/bold yellow]")
    except Exception as e:
        console.print(f"[bold red]Fatal error: {e}[/bold red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

