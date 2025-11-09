# Testing Guide

## Quick Test

Run the test suite to verify everything is set up correctly:

```bash
python3 test.py
```

## What the Tests Check

1. **Python Version** - Verifies Python 3.8+
2. **Dependencies** - Checks if all required packages are installed
3. **Environment File** - Verifies .env exists and is configured
4. **Configuration** - Tests config loading
5. **Memory Store** - Tests ChromaDB + DuckDB initialization
6. **Orchestrator** - Tests agent system initialization
7. **CLI Commands** - Verifies CLI works
8. **LLM Provider** - Checks LLM configuration

## Expected Output

### Before Setup
```
✅ PASS: Python Version
❌ FAIL: Dependencies
❌ FAIL: Environment File
```

### After Setup
```
✅ PASS: Python Version
✅ PASS: Dependencies
✅ PASS: Environment File
✅ PASS: Configuration
✅ PASS: Memory Store
✅ PASS: Orchestrator
✅ PASS: CLI Commands
✅ PASS: LLM Provider
```

## Running Tests After Setup

### 1. Install Dependencies

```bash
# With uv (fast)
./setup-uv.sh

# Or with pip
./setup.sh
```

### 2. Run Tests

```bash
python3 test.py
```

### 3. Test Individual Components

```bash
# Test CLI
python3 cli.py --help
python3 cli.py status

# Test with Ollama (if configured)
python3 cli.py test --provider ollama

# Test with Claude (if configured)
python3 cli.py test --provider claude
```

## Manual Testing

### Test Memory Store
```python
from src.memory.store import MemoryStore

store = MemoryStore()
store.store_task("test_001", "Test", "Description", "high", "pending")
tasks = store.get_tasks()
print(f"Tasks: {len(tasks)}")
store.close()
```

### Test Orchestrator
```python
from src.orchestrator import Orchestrator

orchestrator = Orchestrator()
print(f"Provider: {orchestrator.llm_provider}")
print(f"Agents: {list(orchestrator.agents.keys())}")
orchestrator.close()
```

### Test CLI Commands
```bash
# Check status
python3 cli.py status

# Test chat (requires LLM configured)
python3 cli.py chat "hello"

# List tasks
python3 cli.py tasks
```

## Troubleshooting

### "Dependencies not installed"
```bash
# Install with uv
./setup-uv.sh

# Or with pip
./setup.sh
```

### ".env file not found"
```bash
# Create .env
./setup.sh

# Or manually create .env with:
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1
```

### "LLM Provider not configured"
- For Ollama: Make sure `ollama serve` is running
- For Claude: Add `ANTHROPIC_API_KEY` to .env

### "Memory store fails"
- Check disk space
- Ensure `./data/` directory is writable
- Try deleting `./data/` and recreating

## Continuous Testing

Add to your workflow:

```bash
# Run tests before committing
python3 test.py

# Run specific test
python3 -c "from test import test_memory_store; test_memory_store()"
```

---

**Run `python3 test.py` to verify your setup!** 🧪

