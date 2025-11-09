# Using uv with AI-CoS

[uv](https://github.com/astral-sh/uv) is an extremely fast Python package installer and resolver written in Rust. It's **10-100x faster** than pip!

## Why Use uv?

- ⚡ **10-100x faster** than pip
- 🔒 **More reliable** dependency resolution
- 📦 **Better caching** - packages are cached globally
- 🛠️ **Drop-in replacement** - use `uv pip` instead of `pip`

## Installation

### Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with Homebrew (macOS)
brew install uv

# Or with pip
pip install uv
```

### Verify Installation

```bash
uv --version
```

## Using uv with AI-CoS

### Quick Setup with uv

```bash
# Use the uv setup script
./setup-uv.sh
```

### Manual Setup with uv

```bash
# Create virtual environment
uv venv

# Activate it
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install dependencies (much faster!)
uv pip install -r requirements.txt

# Install as command
uv pip install -e .
```

### Daily Usage

All commands work the same, just use `uv pip` instead of `pip`:

```bash
# Install package
uv pip install package-name

# Install from requirements
uv pip install -r requirements.txt

# Install in development mode
uv pip install -e .

# Upgrade package
uv pip install --upgrade package-name

# Uninstall
uv pip uninstall package-name
```

## Comparison

| Task | pip | uv |
|------|-----|-----|
| Install requirements.txt | ~30s | ~3s |
| Resolve dependencies | Slow | Fast |
| Cache | Local only | Global |
| Speed | Baseline | 10-100x faster |

## Tips

1. **Global cache**: uv caches packages globally, so reinstalling is instant
2. **Faster CI/CD**: Use uv in your CI pipelines for faster builds
3. **Drop-in replacement**: Just replace `pip` with `uv pip` - everything works the same
4. **Virtual environments**: `uv venv` creates venvs just like `python -m venv`

## Troubleshooting

### "uv: command not found"
- Make sure uv is installed: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Restart your terminal after installation
- Check PATH: `echo $PATH`

### "Permission denied"
- On macOS/Linux, you might need to add `~/.cargo/bin` to PATH
- Or install with: `cargo install uv`

### Works with existing venv
- Yes! You can use `uv pip` in any existing virtual environment
- Just activate your venv and use `uv pip` instead of `pip`

---

**Enjoy the speed boost!** ⚡

For more info: https://github.com/astral-sh/uv

