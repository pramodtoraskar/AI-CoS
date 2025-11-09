# Installation Guide

## Install as `ai-cos` Command

After setup, you can install AI-CoS as a command so you can use `ai-cos` instead of `python cli.py`.

### Quick Install

**With uv (Recommended - Fast!):**
```bash
# Make sure you're in the AI-CoS directory
cd AI-CoS

# Activate your virtual environment
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install in development mode with uv
uv pip install -e .
```

**With pip:**
```bash
# Make sure you're in the AI-CoS directory
cd AI-CoS

# Activate your virtual environment
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install in development mode
pip install -e .
```

### Verify Installation

```bash
# Check if ai-cos command is available
ai-cos --help

# Should show all available commands
```

### Usage

Now you can use `ai-cos` directly:

```bash
# Instead of: python cli.py tui
ai-cos tui

# Instead of: python cli.py chat "hello"
ai-cos chat "hello"

# Instead of: python cli.py brief
ai-cos brief

# Check status
ai-cos status

# Test providers
ai-cos test --provider ollama
```

### Uninstall

If you want to remove the command:

```bash
# With uv
uv pip uninstall ai-cos

# Or with pip
pip uninstall ai-cos
```

### Troubleshooting

**"Command not found: ai-cos"**
- Make sure virtual environment is activated
- Run `pip install -e .` again
- Check that `~/.local/bin` or virtual env's `bin` is in your PATH

**"Module not found"**
- Ensure you're in the AI-CoS directory when installing
- Activate virtual environment first
- Run `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`) before installing

**About uv:**
- `uv` is a fast Python package installer (10-100x faster than pip)
- Install it: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Works exactly like pip but much faster
- You can use `uv pip` as a drop-in replacement for `pip`

---

**That's it!** Now you can use the cleaner `ai-cos` command everywhere! 🎉

