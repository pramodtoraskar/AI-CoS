#!/bin/bash
# Setup script for AI-CoS using uv (fast!)

echo "🧠 Setting up AI-CoS with uv..."

# Check for uv
if ! command -v uv &> /dev/null; then
    echo "❌ uv not found!"
    echo ""
    echo "Install uv first:"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo ""
    echo "Or use regular setup: ./setup.sh"
    exit 1
fi

echo "✅ Using uv for fast installation"

# Create virtual environment with uv
if [ ! -d "venv" ]; then
    echo "Creating virtual environment with uv..."
    uv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies with uv (much faster!)
echo "Installing dependencies with uv..."
uv pip install --upgrade pip
uv pip install -r requirements.txt

# Create data directories
echo "Creating data directories..."
mkdir -p data
mkdir -p output
mkdir -p credentials

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cat > .env << EOF
# LLM Configuration
# Option 1: Fully Local (Ollama - recommended, no API key needed!)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
# Install Ollama: https://ollama.ai
# Then run: ollama pull llama3.1

# Option 2: Claude API (requires internet and API key)
# LLM_PROVIDER=claude
# ANTHROPIC_API_KEY=your_anthropic_api_key_here
# Get your key from: https://console.anthropic.com/

# Jira Integration (optional)
# JIRA_SERVER=https://your-domain.atlassian.net
# JIRA_EMAIL=your_email@example.com
# JIRA_API_TOKEN=your_jira_api_token

# Slack Integration (optional)
# SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
# SLACK_CHANNEL_ID=your_channel_id

# Scheduling
MORNING_ROUTINE_TIME=07:30
EVENING_ROUTINE_TIME=20:00
TIMEZONE=America/Los_Angeles
EOF
    echo "✅ Created .env file - please add your ANTHROPIC_API_KEY if using Claude!"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "✅ Setup complete with uv!"
echo ""
echo "Next steps:"
echo ""
echo "Install as command:"
echo "  uv pip install -e ."
echo "  # Now you can use: ai-cos instead of python cli.py"
echo ""
echo "Option A: Fully Local (Recommended - No API key needed!)"
echo "1. Install Ollama: https://ollama.ai"
echo "2. Pull a model: ollama pull llama3.1"
echo "3. Start Ollama: ollama serve"
echo "4. Run: ai-cos tui"
echo ""
echo "Option B: Use Claude API"
echo "1. Edit .env: Set LLM_PROVIDER=claude"
echo "2. Add ANTHROPIC_API_KEY (get from https://console.anthropic.com/)"
echo "3. Run: ai-cos tui"
echo ""

