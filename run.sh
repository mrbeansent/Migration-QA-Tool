#!/bin/bash
# Migration QA Tool Runner - Automatically activates virtual environment

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run ./setup.sh first to set up the environment."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if domain was provided
if [ -z "$1" ]; then
    echo "Usage: ./run.sh <domain>"
    echo "Example: ./run.sh https://example.com"
    deactivate
    exit 1
fi

# Run the migration QA tool
python migration_qa.py "$1"

# Deactivate when done
deactivate
