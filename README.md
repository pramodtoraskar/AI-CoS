# AI-CoS: Personal AI Chief-of-Staff (Local Edition)

> "Help Pramod operate at peak clarity and calm focus by coordinating all goals, workstreams, and learning in a single intelligent system."

**AI-CoS v1 (Local Edition)** - A fully local, privacy-focused AI Chief-of-Staff system that runs entirely on your MacBook. No external web services, no cloud dependencies - just you, Claude, and your local data.

## 🎯 Core Domains

1. **Work Ops** – Jira, meetings, Dataverse projects, team mentoring
2. **Learning & AI Mastery** – courses, reading, research logs
3. **Personal Execution** – daily focus, health, family events
4. **Reflection & Growth** – weekly review, progress summaries

## ✨ Features

- 🏠 **Fully Local** - All data stored on your MacBook
- 🔒 **Privacy-First** - No cloud storage, no external services (with Ollama)
- 🧠 **Dual LLM Support** - Ollama (fully local) or Claude API
- 💻 **Beautiful Terminal UI** - Rich, interactive terminal interface
- 🤖 **5 Specialized Agents** - Planner, Jira, Learning, Meeting, Reflection
- 📊 **Local Memory** - ChromaDB + DuckDB for vector and structured storage
- ⏰ **Automated Routines** - Morning briefs and evening summaries

## 🏗️ Architecture

```
┌─────────────────┐
│   Your MacBook   │
└────────┬─────────┘
         │
    ┌────▼─────┐
    │Orchestrator│
    └────┬─────┘
         │
    ┌────┴─────────────────────────────┐
    │                                    │
┌───▼────┐  ┌───▼────┐  ┌───▼────┐  ┌───▼────┐
│ Planner│  │  Jira  │  │Learning│  │Meeting │
└────────┘  └────────┘  └────────┘  └────────┘
    │
┌───▼────┐
│Reflection│
└─────────┘
    │
┌───▼────┐      ┌──────────┐
│ Memory │      │  Ollama  │
│  Store │◄─────┤ (Local)  │
└────────┘      └──────────┘
         OR
┌───▼────┐      ┌──────────┐
│ Memory │      │  Claude  │
│  Store │◄─────┤  (API)   │
└────────┘      └──────────┘
```

## 🧩 Agent Roster

| Agent | Description | Capabilities |
|-------|-------------|--------------|
| **🧭 Planner Agent** | 7-day planning, time-boxing, priority matrix | Daily focus summary, weekly plans, task creation |
| **📊 Jira Agent** | Reads open issues, drafts updates, creates sprint briefs | Issue tracking, blocker detection, sprint summaries |
| **🧑‍🏫 Learning Agent** | Tracks AI/ML courses & papers, suggests study slots | Progress tracking, study suggestions, learning items |
| **💬 Meeting Agent** | Captures notes, actions, sends summaries | Note processing, action extraction |
| **📘 Reflection Agent** | Writes daily log and weekly report from memory | Daily reflections, weekly summaries, progress tracking |

## 🚀 Quick Start

### 1. Installation

**Option A: Using uv (Recommended - Fast!)**

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Run uv setup script
./setup-uv.sh

# Or manually with uv:
uv venv
source venv/bin/activate
uv pip install -r requirements.txt
uv pip install -e .
```

**Option B: Using pip**

```bash
# Run setup script
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

After installation, you can use `ai-cos` instead of `python cli.py`!

### 2. Choose Your LLM Provider

**Option A: Fully Local (Recommended - No API Key!)**

1. Install [Ollama](https://ollama.ai)
2. Pull a model: `ollama pull llama3.1` (or `mistral`, `codellama`, etc.)
3. Start Ollama: `ollama serve` (runs in background)

**Option B: Claude API (Requires Internet)**

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Create an account or sign in
3. Navigate to API Keys
4. Create a new API key

### 3. Configuration

Create/edit `.env` file:

**For Ollama (Fully Local):**
```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
```

**For Claude API:**
```bash
LLM_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Optional: Jira Integration
# JIRA_SERVER=https://your-domain.atlassian.net
# JIRA_EMAIL=your_email@example.com
# JIRA_API_TOKEN=your_jira_api_token

# Optional: Slack Integration
# SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
# SLACK_CHANNEL_ID=your_channel_id

# Scheduling (optional)
MORNING_ROUTINE_TIME=07:30
EVENING_ROUTINE_TIME=20:00
TIMEZONE=America/Los_Angeles
```

### 4. Launch!

**Terminal UI (Recommended):**
```bash
ai-cos tui
# Or: python cli.py tui
```

**Or use CLI commands:**
```bash
# Chat with AI-CoS
ai-cos chat "What should I focus on today?"

# Generate morning brief
ai-cos brief

# Generate evening summary
ai-cos summary

# List tasks
ai-cos tasks

# Check provider status
ai-cos status

# Start scheduler (runs routines automatically)
ai-cos schedule
```

## 💻 Terminal UI Commands

When running `ai-cos tui`, you can use:

- `chat <query>` - Chat with AI-CoS
- `brief` - Generate morning brief
- `summary` - Generate evening summary
- `tasks` - List all tasks
- `learning` - View learning progress
- `reflect` - Create daily reflection
- `help` - Show menu
- `quit` / `exit` - Exit

Or just type your question directly - AI-CoS will route it to the right agent!

## 📅 Daily Routine

### Morning Routine (07:30 AM)

1. Fetch calendar + Jira issues due today
2. Generate "Morning Brief" with:
   - Top 3 priorities
   - Time-boxed schedule
   - Blockers and dependencies
   - Learning suggestions
3. Display in terminal (or save to file)

### During Day

- Quick queries: `chat "what is today's focus?"`
- Auto-sync notes after meetings
- Track learning progress

### Evening Routine (8 PM)

- Summarize completed work + learning minutes
- Create next-day priority list
- Log into Reflection memory
- Generate daily reflection

## 🗂️ Project Structure

```
AI-CoS/
├── src/
│   ├── agents/          # Agent implementations
│   │   ├── base.py
│   │   ├── planner.py
│   │   ├── jira_agent.py
│   │   ├── learning.py
│   │   ├── meeting.py
│   │   └── reflection.py
│   ├── memory/         # Memory storage
│   │   └── store.py   # ChromaDB + DuckDB
│   ├── llm/            # LLM client
│   │   └── client.py  # Claude client
│   └── orchestrator.py # Main orchestrator
├── tui.py              # Terminal UI
├── cli.py              # CLI commands
├── scheduler.py        # Daily routines
├── config.py          # Configuration
├── requirements.txt    # Dependencies
├── setup.sh           # Setup script
└── README.md          # This file
```

## 🔧 Development

### Adding a New Agent

1. Create a new file in `src/agents/`
2. Inherit from `BaseAgent`
3. Implement the `execute()` method
4. Register in `orchestrator.py`

Example:

```python
from src.agents.base import BaseAgent

class MyAgent(BaseAgent):
    def __init__(self, memory_store, llm_client):
        super().__init__("My Agent", memory_store, llm_client)
    
    def execute(self, query: str, context=None):
        # Your agent logic here
        return {"status": "success", "result": "..."}
```

## 🔌 Optional Integrations

### Jira

1. Get API token from [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Add credentials to `.env`
3. Jira Agent will automatically sync issues

### Slack

1. Create a Slack app and bot
2. Get bot token
3. Add to `.env`
4. Meeting Agent can send summaries to Slack

## 📊 Memory Storage

- **ChromaDB**: Vector storage for semantic search (local)
- **DuckDB**: Structured data - tasks, notes, reflections, learning items (local)

All data is stored in `./data/` directory on your MacBook.

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python3 test.py
```

This will check:
- Python version
- Dependencies installation
- Configuration
- Memory store
- Orchestrator
- CLI commands
- LLM provider setup

See [TESTING.md](TESTING.md) for detailed testing guide.

## 🛠️ Troubleshooting

### "ANTHROPIC_API_KEY not set"
- Check `.env` file exists
- Verify `ANTHROPIC_API_KEY` is set correctly
- Get key from https://console.anthropic.com/

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Memory Store Issues
- Ensure `./data/` directory exists and is writable
- Check disk space
- Reset by deleting `./data/` directory (will lose all data)

### Import Errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version (3.8+ required)

## 🗺️ Roadmap

- [x] Foundation: Planner + Reflection agents, local memory DB
- [x] Work Integration: Jira + Calendar connectors
- [x] Learning Hub: Track AI courses and knowledge memory
- [x] Terminal UI: Beautiful local interface
- [ ] Voice Interface: Voice commands and responses
- [ ] Advanced Analytics: Progress tracking, goal alignment
- [ ] Mobile Companion: iOS/Android app

## 📝 License

MIT License - feel free to customize for your needs!

## 🤝 Contributing

This is a personal project, but suggestions and improvements are welcome!

---

**Built with ❤️ for peak clarity and calm focus**

**Local Edition** - Your data stays on your MacBook. Always.
