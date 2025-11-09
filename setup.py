"""Setup script for ai-cos (fallback for older pip versions)."""
from setuptools import setup, find_packages

setup(
    name="ai-cos",
    version="0.1.0",
    description="Personal AI Chief-of-Staff - Local Edition",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Pramod Toraskar",
    packages=find_packages(),
    py_modules=["cli", "config", "scheduler", "tui"],
    install_requires=[
        "anthropic>=0.18.0",
        "langchain>=0.1.0",
        "langchain-community>=0.0.20",
        "chromadb>=0.4.22",
        "duckdb>=0.10.0",
        "typer>=0.9.0",
        "rich>=13.7.0",
        "prompt-toolkit>=3.0.0",
        "schedule>=1.2.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.1.0",
        "pyyaml>=6.0.1",
        "pandas>=2.1.0",
        "numpy>=1.26.0",
        "python-dateutil>=2.8.2",
        "pytz>=2024.1",
    ],
    entry_points={
        "console_scripts": [
            "ai-cos=cli:app",
        ],
    },
    python_requires=">=3.8",
)

