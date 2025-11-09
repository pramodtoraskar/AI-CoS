#!/bin/bash
# Setup script for AI-CoS

echo "🧠 Setting up AI-CoS..."

# Check for uv
if command -v uv &> /dev/null; then
    USE_UV=true
    echo "✅ Found uv - using it for faster installation"
else
    USE_UV=false
    echo "ℹ️  uv not found - using pip (install uv for faster setup: curl -LsSf https://astral.sh/uv/install.sh | sh)"
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    if [ "$USE_UV" = true ]; then
        uv venv
    else
        python3 -m venv venv
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
if [ "$USE_UV" = true ]; then
    echo "Using uv (fast!)..."
    uv pip install --upgrade pip
    uv pip install -r requirements.txt
else
    pip install --upgrade pip
    pip install -r requirements.txt
fi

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
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo ""
echo "Install as command (optional but recommended):"
if [ "$USE_UV" = true ]; then
    echo "  uv pip install -e ."
else
    echo "  pip install -e ."
fi
echo "  # Now you can use: ai-cos instead of python cli.py"
echo ""
echo "Option A: Fully Local (Recommended - No API key needed!)"
echo "1. Install Ollama: https://ollama.ai"
echo "2. Pull a model: ollama pull llama3.1"
echo "3. Start Ollama: ollama serve"
echo "4. Run: ai-cos tui  (or: python cli.py tui)"
echo ""
echo "Option B: Use Claude API"
echo "1. Edit .env: Set LLM_PROVIDER=claude"
echo "2. Add ANTHROPIC_API_KEY (get from https://console.anthropic.com/)"
echo "3. Run: ai-cos tui  (or: python cli.py tui)"
echo ""
