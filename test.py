#!/usr/bin/env python3
"""Test script for AI-CoS v1."""
import sys
from pathlib import Path
import subprocess

def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_success(text):
    """Print success message."""
    print(f"✅ {text}")

def print_error(text):
    """Print error message."""
    print(f"❌ {text}")

def print_warning(text):
    """Print warning message."""
    print(f"⚠️  {text}")

def check_python_version():
    """Check Python version."""
    print_header("Python Version Check")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print_success(f"Python {version.major}.{version.minor}.{version.micro} (✓ 3.8+ required)")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor}.{version.micro} (requires 3.8+)")
        return False

def check_dependencies():
    """Check if dependencies are installed."""
    print_header("Dependencies Check")
    
    required_modules = [
        "typer",
        "rich",
        "pydantic",
        "pydantic_settings",
        "chromadb",
        "duckdb",
        "langchain",
        "langchain_community",
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print_success(f"{module}")
        except ImportError:
            print_error(f"{module} - NOT INSTALLED")
            missing.append(module)
    
    if missing:
        print_warning(f"\nMissing {len(missing)} dependencies")
        print("\nTo install dependencies:")
        print("  Option 1 (with uv - fast):")
        print("    ./setup-uv.sh")
        print("  Option 2 (with pip):")
        print("    ./setup.sh")
        print("  Option 3 (manual):")
        print("    pip install -r requirements.txt")
        return False
    
    print_success("All dependencies installed!")
    return True

def check_env_file():
    """Check if .env file exists."""
    print_header("Configuration Check")
    
    env_file = Path(".env")
    if env_file.exists():
        print_success(".env file exists")
        
        # Read and check key settings
        content = env_file.read_text()
        if "LLM_PROVIDER" in content:
            print_success("LLM_PROVIDER configured")
        else:
            print_warning("LLM_PROVIDER not set in .env")
        
        if "ANTHROPIC_API_KEY" in content and "your_" not in content:
            print_success("ANTHROPIC_API_KEY configured")
        elif "LLM_PROVIDER=ollama" in content:
            print_success("Using Ollama (no API key needed)")
        else:
            print_warning("ANTHROPIC_API_KEY not configured (needed for Claude)")
        
        return True
    else:
        print_warning(".env file not found")
        print("\nTo create .env file:")
        print("  Run: ./setup.sh or ./setup-uv.sh")
        return False

def test_config():
    """Test configuration loading."""
    print_header("Configuration Loading Test")
    
    try:
        sys.path.insert(0, str(Path.cwd()))
        from config import settings
        print_success(f"Config loads successfully")
        print(f"   LLM Provider: {settings.llm_provider}")
        print(f"   Ollama Model: {settings.ollama_model}")
        print(f"   Memory DB: {settings.memory_db_path}")
        return True
    except Exception as e:
        print_error(f"Config loading failed: {e}")
        return False

def test_memory_store():
    """Test memory store initialization."""
    print_header("Memory Store Test")
    
    try:
        sys.path.insert(0, str(Path.cwd()))
        from src.memory.store import MemoryStore
        
        store = MemoryStore()
        print_success("Memory store initializes")
        
        # Test storing a task
        from datetime import datetime
        store.store_task(
            task_id="test_001",
            title="Test Task",
            description="This is a test task",
            priority="high",
            status="pending",
            agent_type="planner"
        )
        print_success("Can store tasks")
        
        # Test retrieving tasks
        tasks = store.get_tasks(limit=1)
        if tasks:
            print_success(f"Can retrieve tasks ({len(tasks)} found)")
        
        store.close()
        print_success("Memory store closes cleanly")
        return True
    except Exception as e:
        print_error(f"Memory store test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_orchestrator():
    """Test orchestrator initialization."""
    print_header("Orchestrator Test")
    
    try:
        sys.path.insert(0, str(Path.cwd()))
        from src.orchestrator import Orchestrator
        
        orchestrator = Orchestrator()
        print_success("Orchestrator initializes")
        print_success(f"LLM Provider: {orchestrator.llm_provider}")
        print_success(f"Agents registered: {len(orchestrator.agents)}")
        
        for agent_name in orchestrator.agents.keys():
            print(f"   ✓ {agent_name}")
        
        orchestrator.close()
        print_success("Orchestrator closes cleanly")
        return True
    except Exception as e:
        print_error(f"Orchestrator test failed: {e}")
        if "ANTHROPIC_API_KEY" in str(e) or "Ollama" in str(e):
            print_warning("This is expected if LLM provider is not configured")
            print_warning("Configure .env file with LLM_PROVIDER and API keys")
        import traceback
        traceback.print_exc()
        return False

def test_cli():
    """Test CLI commands."""
    print_header("CLI Commands Test")
    
    try:
        # Test --help
        result = subprocess.run(
            [sys.executable, "cli.py", "--help"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            print_success("CLI --help works")
            # Check for key commands
            if "chat" in result.stdout and "brief" in result.stdout:
                print_success("Key commands available")
            return True
        else:
            print_error(f"CLI test failed: {result.stderr}")
            return False
    except Exception as e:
        print_error(f"CLI test failed: {e}")
        return False

def test_llm_provider():
    """Test LLM provider connection."""
    print_header("LLM Provider Test")
    
    try:
        sys.path.insert(0, str(Path.cwd()))
        from config import settings
        from src.llm.client import LLMClient
        
        provider = settings.llm_provider
        print(f"Testing {provider.upper()}...")
        
        if provider == "ollama":
            print_warning("Testing Ollama connection...")
            print_warning("Make sure Ollama is running: ollama serve")
        elif provider == "claude":
            print_warning("Testing Claude API connection...")
            print_warning("Make sure ANTHROPIC_API_KEY is set in .env")
        
        # Don't actually test connection (requires API/network)
        # Just verify client can be created
        try:
            client = LLMClient(provider=provider)
            print_success(f"{provider.upper()} client can be created")
            print_warning("Full connection test skipped (requires API/network)")
            return True
        except ValueError as e:
            if "not set" in str(e) or "not running" in str(e):
                print_warning(f"{provider.upper()} not configured: {e}")
                print_warning("This is OK - configure in .env to use")
                return True
            raise
        
    except Exception as e:
        print_error(f"LLM provider test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("\n" + "🧠" * 30)
    print("  AI-CoS v1 Test Suite")
    print("🧠" * 30)
    
    results = []
    
    # Basic checks
    results.append(("Python Version", check_python_version()))
    results.append(("Dependencies", check_dependencies()))
    results.append(("Environment File", check_env_file()))
    
    # If dependencies are installed, run more tests
    if results[1][1]:  # Dependencies check passed
        results.append(("Configuration", test_config()))
        results.append(("Memory Store", test_memory_store()))
        results.append(("Orchestrator", test_orchestrator()))
        results.append(("CLI Commands", test_cli()))
        results.append(("LLM Provider", test_llm_provider()))
    
    # Summary
    print_header("Test Summary")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print_success("All tests passed! 🎉")
        print("\nNext steps:")
        print("  1. Configure .env with your LLM provider")
        print("  2. Run: ai-cos tui  (or: python cli.py tui)")
        print("  3. Or test: ai-cos status")
    else:
        print_warning("Some tests failed")
        print("\nTo fix:")
        if not results[1][1]:  # Dependencies failed
            print("  Install dependencies: ./setup.sh or ./setup-uv.sh")
        if not results[2][1]:  # Env file failed
            print("  Create .env: ./setup.sh or ./setup-uv.sh")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

