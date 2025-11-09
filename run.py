#!/usr/bin/env python3
"""Quick run script for AI-CoS."""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def main():
    """Main entry point."""
    import typer
    from cli import app
    
    # Run the CLI app
    app()

if __name__ == "__main__":
    main()

