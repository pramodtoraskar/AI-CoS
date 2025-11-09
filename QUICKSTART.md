# Quick Start Guide (Local Edition)

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies

**Option A: Using uv (Fast - Recommended!)**

```bash
# Install uv if needed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Run uv setup
./setup-uv.sh

# Or manually:
uv venv
source venv/bin/activate
uv pip install -r requirements.txt
```

**Option B: Using pip**

```bash
# Use setup script
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Choose LLM Provider

**Option A: Fully Local (Recommended - No API Key!)**

1. Install [Ollama](https://ollama.ai)
2. Pull a model: `ollama pull llama3.1`
3. Start Ollama: `ollama serve`

**Option B: Claude API (Requires Internet)**

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Get your API key
3. Add to `.env`: `ANTHROPIC_API_KEY=sk-ant-your-key-here`

### Step 3: Configure

Edit `.env` file:

**For Ollama (Fully Local):**
```bash
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1
```

**For Claude API:**
```bash
LLM_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Step 4: Install as Command (Optional)

```bash
# With uv (if using uv)
uv pip install -e .

# Or with pip
pip install -e .

# Now you can use: ai-cos instead of python cli.py
```

### Step 5: Run!

**Launch Terminal UI (Recommended):**
```bash
ai-cos tui
# Or: python cli.py tui
```

**Or use CLI commands:**
```bash
ai-cos chat "What should I focus on today?"
# Or: python cli.py chat "What should I focus on today?"
```

## 📖 Common Commands

### Terminal UI
```bash
ai-cos tui
# Or: python cli.py tui
```
Then use commands like:
- `chat what should I focus on today?`
- `brief` - Morning brief
- `tasks` - List tasks
- `learning` - Learning progress
- `reflect` - Daily reflection

### CLI Commands
```bash
# Chat
ai-cos chat "Create a task: Review PR"

# Morning brief
ai-cos brief

# Evening summary
ai-cos summary

# List tasks
ai-cos tasks

# Check status
ai-cos status

# Start scheduler (runs routines automatically)
ai-cos schedule
```

### Example Usage
```bash
python example_usage.py
```

## 🎯 First Things to Try

1. **Launch Terminal UI**
   ```bash
   ai-cos tui
   ```

2. **Generate Morning Brief**
   - In TUI: Type `brief`
   - Or CLI: `ai-cos brief`

3. **Create a Task**
   - In TUI: Type `chat create a task: Review documentation`
   - Or CLI: `ai-cos chat "Create a task: Review documentation"`

4. **Add Learning Item**
   - In TUI: Type `chat add learning item: Complete Python course`
   - Or CLI: `ai-cos chat "Add learning item: Complete Python course"`

5. **Daily Reflection**
   - In TUI: Type `reflect`
   - Or CLI: `ai-cos chat "Create daily reflection"`

## 🔧 Troubleshooting

### "Ollama not running"
```bash
# Start Ollama
ollama serve

# Check if model is pulled
ollama list

# Pull model if needed
ollama pull llama3.1
```

### "ANTHROPIC_API_KEY not set" (if using Claude)
- Check `.env` file exists
- Verify API key is correct (starts with `sk-ant-`)
- Get key from https://console.anthropic.com/
- Or switch to Ollama for fully local use!

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "ChromaDB Error"
- Ensure `./data/` directory exists
- Check write permissions: `chmod -R 755 ./data`

### Terminal UI Not Working
- Make sure `prompt-toolkit` is installed: `pip install prompt-toolkit`
- Try CLI mode instead: `python cli.py chat "hello"`

## 💡 Tips

- **Start with TUI** - It's the most user-friendly interface
- **Use CLI for automation** - Great for scripts and cron jobs
- **Set up scheduler** - Automatic morning/evening routines
- **All data is local** - Stored in `./data/` on your MacBook
- **Privacy first** - No data leaves your machine (except Claude API calls)

## 📚 Next Steps

1. **Configure Integrations** (optional):
   - Jira: Add credentials to `.env`
   - Slack: Add bot token to `.env`

2. **Set Up Scheduler**:
   - Edit `MORNING_ROUTINE_TIME` and `EVENING_ROUTINE_TIME` in `.env`
   - Run: `python cli.py schedule`

3. **Customize Agents**:
   - Edit agent files in `src/agents/`
   - Add your own logic and prompts

---

**Need help?** Check the main [README.md](README.md) for detailed documentation.
