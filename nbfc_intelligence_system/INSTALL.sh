#!/bin/bash

echo "================================================"
echo "NBFC Intelligence System - Automated Installer"
echo "================================================"

# Check Python version
echo ""
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "ERROR: Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing Python packages..."
pip install -r requirements.txt

# Install Playwright browsers
echo ""
echo "Installing Playwright browsers..."
playwright install chromium

# Create .env from template
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ Created .env - Please edit with your settings"
fi

# Create data directories
echo ""
echo "Creating data directories..."
mkdir -p data/input data/output data/logs

echo ""
echo "================================================"
echo "✓ Installation Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Edit .env with your database credentials"
echo "2. Install PostgreSQL and Ollama (see docs/setup_guide.md)"
echo "3. Run: python scripts/setup_database.py"
echo "4. Run: python scripts/test_ollama.py"
echo "5. Run: python cli/interactive_menu.py"
echo ""