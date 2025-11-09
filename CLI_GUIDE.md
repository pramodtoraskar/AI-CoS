# CLI Guide - Ollama & Claude

AI-CoS supports both **Ollama** (fully local) and **Claude API** (cloud). You can switch between them easily via CLI!

> **Note:** After installing with `pip install -e .`, you can use `ai-cos` instead of `python cli.py`

## 🚀 Quick Commands

### Check Status
```bash
ai-cos status
# Or: python cli.py status
```
Shows current provider, configuration, and connection status for both Ollama and Claude.

### Test Providers
```bash
# Test Ollama
ai-cos test --provider ollama

# Test Claude
ai-cos test --provider claude
```

### Switch Default Provider
```bash
# Switch to Ollama (fully local)
ai-cos switch ollama

# Switch to Claude (API)
ai-cos switch claude
```

## 💬 Using Different Providers

### Chat with Specific Provider
```bash
# Use Ollama
ai-cos chat "What should I focus on today?" --provider ollama

# Use Claude
ai-cos chat "What should I focus on today?" --provider claude

# Use default (from .env)
ai-cos chat "What should I focus on today?"
```

### Morning Brief
```bash
# With Ollama
ai-cos brief --provider ollama

# With Claude
ai-cos brief --provider claude
```

### Evening Summary
```bash
# With Ollama
ai-cos summary --provider ollama

# With Claude
ai-cos summary --provider claude
```

### Terminal UI
```bash
# Launch TUI with Ollama
ai-cos tui --provider ollama

# Launch TUI with Claude
ai-cos tui --provider claude
```

## 📋 All Available Commands

| Command | Description | Provider Flag |
|---------|-------------|---------------|
| `status` | Check provider status | ❌ |
| `test` | Test LLM provider | ✅ `--provider` |
| `switch` | Change default provider | ❌ |
| `chat` | Chat with AI-CoS | ✅ `--provider` |
| `brief` | Morning brief | ✅ `--provider` |
| `summary` | Evening summary | ✅ `--provider` |
| `tasks` | List tasks | ❌ |
| `tui` | Terminal UI | ✅ `--provider` |
| `schedule` | Start scheduler | ❌ |

## 🔄 Switching Providers

### Method 1: CLI Command (Recommended)
```bash
ai-cos switch ollama   # Switch to Ollama
ai-cos switch claude   # Switch to Claude
```

### Method 2: Edit .env File
```bash
# Edit .env
LLM_PROVIDER=ollama  # or claude
```

### Method 3: Use --provider Flag
```bash
# Override default for single command
ai-cos chat "hello" --provider ollama
```

## 🎯 Use Cases

### Fully Local (Ollama)
- ✅ No internet required
- ✅ No API keys needed
- ✅ Complete privacy
- ✅ Works offline
- ⚠️ Requires local model (4-8GB RAM)

**Best for:** Privacy-focused users, offline work, no API costs

### Cloud (Claude)
- ✅ Higher quality responses
- ✅ No local resources needed
- ✅ Always up-to-date
- ⚠️ Requires internet
- ⚠️ Requires API key
- ⚠️ API costs

**Best for:** Best quality, no local resources, always connected

## 💡 Tips

1. **Test both providers:**
   ```bash
   ai-cos test --provider ollama
   ai-cos test --provider claude
   ```

2. **Check status before use:**
   ```bash
   ai-cos status
   ```

3. **Use provider flag for one-off:**
   ```bash
   ai-cos brief --provider claude  # Use Claude just this once
   ```

4. **Set default in .env:**
   ```bash
   LLM_PROVIDER=ollama  # Your preferred default
   ```

5. **Mix and match:**
   - Use Ollama for daily tasks (privacy, offline)
   - Use Claude for important summaries (quality)

## 🔧 Troubleshooting

### "Ollama not running"
```bash
# Start Ollama
ollama serve

# Check status
ai-cos status
```

### "Claude API key not set"
```bash
# Add to .env
ANTHROPIC_API_KEY=sk-ant-your-key

# Or switch to Ollama
ai-cos switch ollama
```

### "Provider not found"
```bash
# Check available providers
ai-cos status

# Test specific provider
ai-cos test --provider ollama
```

---

**Enjoy switching between Ollama and Claude!** 🎉

