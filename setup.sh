#!/bin/bash
# Quick Start Script for Migration QA Tool

echo "🚀 Migration QA Automation - Quick Start"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.7+"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if we're in a virtual environment already
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo ""
    echo "📦 Creating virtual environment..."
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        if [ $? -eq 0 ]; then
            echo "✅ Virtual environment created"
        else
            echo "❌ Failed to create virtual environment"
            exit 1
        fi
    else
        echo "✅ Virtual environment already exists"
    fi
    
    # Activate virtual environment
    echo "🔧 Activating virtual environment..."
    source venv/bin/activate
    
    if [ $? -eq 0 ]; then
        echo "✅ Virtual environment activated"
    else
        echo "❌ Failed to activate virtual environment"
        exit 1
    fi
else
    echo "✅ Already in virtual environment"
fi

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "⚠️  Some dependencies may have failed. Check errors above."
fi

# Install Chromium for Pyppeteer
echo ""
echo "🌐 Setting up browser (this may take a moment)..."
python -c "import asyncio; from pyppeteer import launch; asyncio.get_event_loop().run_until_complete(launch())" 2>/dev/null

echo ""
echo "✅ Setup complete!"
echo ""
echo "⚠️  IMPORTANT: To use the tool, you need to activate the virtual environment first:"
echo ""
echo "  cd ~/Desktop/Migration-QA-Tool"
echo "  source venv/bin/activate"
echo "  python migration_qa.py <domain>"
echo ""
echo "Example:"
echo "  source venv/bin/activate"
echo "  python migration_qa.py https://example.com"
echo ""
echo "To deactivate the virtual environment when done:"
echo "  deactivate"
echo ""
