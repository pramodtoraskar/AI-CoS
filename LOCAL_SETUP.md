# Fully Local Setup Guide

## 🏠 Run AI-CoS Completely Offline (No API Keys!)

AI-CoS can run **100% locally** using Ollama with local models. No internet required after setup!

## Quick Setup

### 1. Install Ollama

**macOS:**
```bash
# Using Homebrew
brew install ollama

# Or download from https://ollama.ai
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Pull a Model

Choose a model based on your MacBook's RAM:

**Recommended Models:**
- `llama3.1` (4.7GB) - Best balance of quality and size
- `llama3.1:8b` (4.7GB) - Faster, good quality
- `mistral` (4.1GB) - Fast and efficient
- `codellama` (3.8GB) - Great for code-related tasks
- `llama3.2` (2.0GB) - Smallest, good for older MacBooks

```bash
# Pull recommended model
ollama pull llama3.1

# Or try others
ollama pull mistral
ollama pull codellama
```

### 3. Start Ollama

```bash
# Start Ollama server (runs in background)
ollama serve

# Or run in foreground to see logs
ollama serve
```

### 4. Configure AI-CoS

Edit `.env` file:

```bash
# Use Ollama (fully local)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
```

### 5. Install as Command (Optional)

```bash
pip install -e .
# Now you can use: ai-cos instead of python cli.py
```

### 6. Run AI-CoS

```bash
ai-cos tui
# Or: python cli.py tui
```

That's it! Everything runs locally on your MacBook! 🎉

## Model Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| `llama3.1` | 4.7GB | ⭐⭐⭐ | ⭐⭐⭐⭐ | General use (recommended) |
| `mistral` | 4.1GB | ⭐⭐⭐⭐ | ⭐⭐⭐ | Fast responses |
| `codellama` | 3.8GB | ⭐⭐⭐ | ⭐⭐⭐⭐ | Code/technical tasks |
| `llama3.2` | 2.0GB | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | Older MacBooks |

## Troubleshooting

### "Ollama not running"
```bash
# Start Ollama
ollama serve

# Check if running
curl http://localhost:11434/api/tags
```

### "Model not found"
```bash
# List available models
ollama list

# Pull the model
ollama pull llama3.1
```

### "Out of memory"
- Use a smaller model: `ollama pull llama3.2`
- Close other applications
- Check available RAM: `top` or Activity Monitor

### Slow responses
- Use a faster model: `mistral` or `llama3.2`
- Close other applications
- Ensure Ollama is using GPU (if available)

## Switching Between Models

You can switch models anytime by editing `.env`:

```bash
# Try a different model
OLLAMA_MODEL=mistral

# Then restart AI-CoS
python cli.py tui
```

## Performance Tips

1. **First run is slower** - Model loads into memory
2. **Keep Ollama running** - Don't close the `ollama serve` process
3. **Use SSD** - Models load faster from SSD
4. **More RAM = Better** - Models stay in memory for faster responses

## Privacy Benefits

✅ **100% Local** - No data sent to external APIs  
✅ **No Internet Required** - Works completely offline  
✅ **No API Keys** - No account needed  
✅ **Your Data Stays Yours** - Everything on your MacBook  

Enjoy your fully private, local AI Chief-of-Staff! 🎉

