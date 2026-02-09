# Setup Guide

Complete step-by-step setup instructions.

## System Requirements

### Minimum
- CPU: 4 cores
- RAM: 8GB
- Storage: 20GB free
- OS: Ubuntu 22.04 / macOS 12+ / Windows 10+

### Recommended
- CPU: 8+ cores
- RAM: 32GB
- Storage: 100GB SSD
- OS: Ubuntu 22.04 LTS

## Step 1: Install Python 3.10+

### Ubuntu
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

### macOS
```bash
brew install python@3.10
```

### Windows
Download from https://www.python.org/downloads/

## Step 2: Install PostgreSQL

### Ubuntu
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### macOS
```bash
brew install postgresql@14
brew services start postgresql@14
```

### Windows
Download from https://www.postgresql.org/download/windows/

## Step 3: Create Database User
```bash
sudo -u postgres psql

postgres=# CREATE USER nbfc_user WITH PASSWORD 'your_password';
postgres=# ALTER USER nbfc_user CREATEDB;
postgres=# \q
```

## Step 4: Install Ollama

### Linux
```bash
curl https://ollama.ai/install.sh | sh
```

### macOS
```bash
brew install ollama
```

### Windows
Download from https://ollama.ai/download

## Step 5: Pull LLM Model
```bash
ollama serve &
ollama pull llama3.2:3b
```

## Step 6: Setup Project
```bash
# Clone repo
git clone <repo-url>
cd nbfc_intelligence_system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright
playwright install chromium

# Configure environment
cp .env.example .env
nano .env  # Edit with your settings
```

## Step 7: Initialize Database
```bash
python scripts/setup_database.py
```

## Step 8: Test System
```bash
# Test Ollama
python scripts/test_ollama.py

# Quick pipeline test
python scripts/quick_test.py
```

## Step 9: Prepare Input Data

Create CSV file in `data/input/`:
```csv
name,website
Bajaj Finance,https://www.bajajfinserv.in
Muthoot Finance,https://www.muthootfinance.com
```

## Step 10: Start Processing
```bash
python cli/interactive_menu.py
```

## Next Steps

- Process 5-10 test NBFCs
- Validate accuracy
- Scale to full dataset
- Export results