"""CLI interface for AI-CoS (local edition)."""
import typer
from typing import Optional
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parent))
from src.orchestrator import Orchestrator
from config import settings

app = typer.Typer(help="AI-CoS CLI - Your Personal AI Chief-of-Staff (Local Edition)")
console = Console()


@app.command()
def chat(
    query: str,
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Chat with AI-CoS."""
    orchestrator = Orchestrator(llm_provider=provider)
    try:
        provider_name = orchestrator.llm_provider.upper()
        console.print(f"[dim]Using: {provider_name}[/dim]\n")
        response = orchestrator.route_query(query)
        console.print("\n[bold]🤖 AI-CoS Response:[/bold]")
        console.print("=" * 50)
        for agent_name, result in response.get("results", {}).items():
            console.print(f"\n[bold cyan][{agent_name.upper()}][/bold cyan]")
            if result.get("status") == "success":
                import json
                console.print(json.dumps(result, indent=2, default=str))
            else:
                console.print(f"[red]Error: {result.get('error')}[/red]")
    finally:
        orchestrator.close()


@app.command(name="brief")
def brief(
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Generate morning brief."""
    morning(provider=provider)


@app.command(name="morning")
def morning(
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Generate morning brief."""
    orchestrator = Orchestrator(llm_provider=provider)
    try:
        provider_name = orchestrator.llm_provider.upper()
        console.print(f"[dim]Using: {provider_name}[/dim]")
        console.print("[bold green]🌅 Generating morning brief...[/bold green]")
        brief = orchestrator.get_morning_brief()
        console.print(Panel(
            f"[bold]Date:[/bold] {brief.get('date')}\n"
            f"[bold]Generated:[/bold] {brief.get('generated_at', '')[:19]}\n"
            f"[dim]Provider: {provider_name}[/dim]",
            title="🌅 Morning Brief",
            border_style="yellow"
        ))
        import json
        console.print(json.dumps(brief, indent=2, default=str))
    finally:
        orchestrator.close()


@app.command(name="summary")
def summary(
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Generate evening summary."""
    evening(provider=provider)


@app.command(name="evening")
def evening(
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Generate evening summary."""
    orchestrator = Orchestrator(llm_provider=provider)
    try:
        provider_name = orchestrator.llm_provider.upper()
        console.print(f"[dim]Using: {provider_name}[/dim]")
        console.print("[bold green]🌙 Generating evening summary...[/bold green]")
        summary = orchestrator.get_evening_summary()
        console.print(Panel(
            f"[bold]Date:[/bold] {summary.get('date')}\n"
            f"[dim]Provider: {provider_name}[/dim]",
            title="🌙 Evening Summary",
            border_style="blue"
        ))
        import json
        console.print(json.dumps(summary, indent=2, default=str))
    finally:
        orchestrator.close()


@app.command()
def tasks(status: Optional[str] = None):
    """List tasks."""
    orchestrator = Orchestrator()
    try:
        tasks_list = orchestrator.memory_store.get_tasks(status=status, limit=50)
        print(f"\n📋 Tasks ({len(tasks_list)} total)")
        print("=" * 50)
        for task in tasks_list:
            print(f"\n• {task.get('title', 'Untitled')}")
            print(f"  Status: {task.get('status')} | Priority: {task.get('priority')}")
            if task.get('description'):
                print(f"  {task.get('description')[:100]}...")
    finally:
        orchestrator.close()


@app.command()
def schedule():
    """Start the scheduler."""
    from scheduler import DailyScheduler
    scheduler = DailyScheduler()
    scheduler.run()


@app.command()
def tui(
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Launch the Terminal UI (interactive mode)."""
    from tui import AI_CoS_TUI
    tui = AI_CoS_TUI(llm_provider=provider)
    tui.run()


@app.command()
def status():
    """Check LLM provider status and configuration."""
    table = Table(title="🔧 AI-CoS Status", show_header=True, header_style="bold magenta")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    # Current provider
    current_provider = settings.llm_provider
    table.add_row("Current Provider", current_provider.upper())
    
    # Ollama status
    if current_provider == "ollama":
        table.add_row("Ollama URL", settings.ollama_base_url)
        table.add_row("Ollama Model", settings.ollama_model)
        
        # Test Ollama connection
        try:
            from src.llm.client import LLMClient
            test_client = LLMClient(provider="ollama")
            test_client.generate("test", temperature=0)
            table.add_row("Ollama Status", "[green]✓ Running[/green]")
        except Exception as e:
            table.add_row("Ollama Status", f"[red]✗ Error: {str(e)[:50]}[/red]")
    else:
        table.add_row("Ollama URL", settings.ollama_base_url)
        table.add_row("Ollama Model", settings.ollama_model)
        table.add_row("Ollama Status", "[dim]Not active[/dim]")
    
    # Claude status
    if current_provider == "claude":
        has_key = "✓ Set" if settings.anthropic_api_key else "✗ Not set"
        table.add_row("Claude API Key", has_key)
        
        # Test Claude connection
        try:
            from src.llm.client import LLMClient
            test_client = LLMClient(provider="claude")
            test_client.generate("test", temperature=0)
            table.add_row("Claude Status", "[green]✓ Connected[/green]")
        except Exception as e:
            table.add_row("Claude Status", f"[red]✗ Error: {str(e)[:50]}[/red]")
    else:
        has_key = "✓ Set" if settings.anthropic_api_key else "✗ Not set"
        table.add_row("Claude API Key", has_key)
        table.add_row("Claude Status", "[dim]Not active[/dim]")
    
    console.print(table)
    console.print("\n[dim]Tip: Use --provider flag to override default provider[/dim]")


@app.command()
def test(
    provider: Optional[str] = typer.Option(None, "--provider", "-p", help="LLM provider: 'ollama' or 'claude'")
):
    """Test LLM provider with a simple query."""
    test_provider = provider or settings.llm_provider
    
    console.print(f"[bold]Testing {test_provider.upper()}...[/bold]\n")
    
    try:
        from src.llm.client import LLMClient
        client = LLMClient(provider=test_provider)
        
        test_prompt = "Say 'Hello from AI-CoS' in one sentence."
        console.print(f"[dim]Prompt: {test_prompt}[/dim]\n")
        
        with console.status(f"[bold green]Testing {test_provider}...", spinner="dots"):
            response = client.generate(test_prompt)
        
        console.print(Panel(
            response,
            title=f"✅ {test_provider.upper()} Response",
            border_style="green"
        ))
        console.print(f"\n[green]✓ {test_provider.upper()} is working![/green]")
        
    except Exception as e:
        console.print(Panel(
            str(e),
            title=f"❌ {test_provider.upper()} Error",
            border_style="red"
        ))
        console.print(f"\n[red]✗ {test_provider.upper()} test failed[/red]")


@app.command()
def switch(provider: str = typer.Argument(..., help="Provider to switch to: 'ollama' or 'claude'")):
    """Switch default LLM provider in .env file."""
    if provider not in ["ollama", "claude"]:
        console.print(f"[red]Error: Provider must be 'ollama' or 'claude', got '{provider}'[/red]")
        raise typer.Exit(1)
    
    env_file = Path(".env")
    if not env_file.exists():
        console.print("[yellow]No .env file found. Creating one...[/yellow]")
        env_file.write_text(f"LLM_PROVIDER={provider}\n")
    else:
        # Read and update .env
        content = env_file.read_text()
        lines = content.split("\n")
        
        # Update or add LLM_PROVIDER
        updated = False
        for i, line in enumerate(lines):
            if line.startswith("LLM_PROVIDER="):
                lines[i] = f"LLM_PROVIDER={provider}"
                updated = True
                break
        
        if not updated:
            lines.append(f"LLM_PROVIDER={provider}")
        
        env_file.write_text("\n".join(lines))
    
    console.print(f"[green]✓ Switched default provider to {provider.upper()}[/green]")
    console.print(f"[dim]Restart AI-CoS for changes to take effect[/dim]")


def main():
    """Main entry point for ai-cos command."""
    app()

if __name__ == "__main__":
    main()

