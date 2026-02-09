# NBFC Intelligence System

Automated data extraction and analysis system for Non-Banking Financial Companies (NBFCs) in India.

## Features

- 🤖 **Automated Web Scraping** - Extract data from 10,000+ NBFC websites
- 🧠 **AI-Powered Extraction** - Uses local LLM (Llama 3.2 3B) for intelligent data extraction
- 💾 **PostgreSQL Database** - Structured storage with JSONB support
- 📊 **Quality Scoring** - Confidence scoring and review queue for data quality
- 📁 **CSV/Excel Support** - Flexible input from spreadsheets
- 🎯 **Smart Categorization** - Automatically identifies lending focus (MSME, Rural, EV, etc.)

## Quick Start

### 1. Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Ollama
- 8GB+ RAM

### 2. Installation
```bash
# Clone repository
git clone <repo-url>
cd nbfc_intelligence_system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Install Ollama and pull model
curl https://ollama.ai/install.sh | sh
ollama pull llama3.2:3b
```

### 3. Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
nano .env
```

**Required settings:**
- Database credentials (PostgreSQL)
- Ollama configuration
- Processing parameters

### 4. Database Setup
```bash
# Create database and schema
python scripts/setup_database.py
```

### 5. Run Tests
```bash
# Test Ollama
python scripts/test_ollama.py

# Quick pipeline test
python scripts/quick_test.py
```

### 6. Start Processing
```bash
# Run interactive CLI
python cli/interactive_menu.py
```

## Usage

### Input File Format

**CSV Example:**
```csv
name,website
Bajaj Finance,https://www.bajajfinserv.in
Muthoot Finance,https://www.muthootfinance.com
```

**Excel Example:**
| NBFC Name | Website URL | Location |
|-----------|------------|----------|
| Bajaj Finance | https://www.bajajfinserv.in | Mumbai |

### Processing Options

1. **Single NBFC** - Test on one company
2. **Multiple NBFCs** - Process specific rows (e.g., 1,5,10,15)
3. **Row Range** - Process rows 1-100
4. **All NBFCs** - Process entire file

### Extracted Data

For each NBFC, the system extracts:

- **Company Description** - What they do
- **Lending Focus** - MSME, Rural, EV, Semi-urban, etc.
- **Products** - Loan products and services
- **Investors** - Banks, PE investors, parent companies
- **Confidence Score** - Quality metric (0-100%)

## Architecture
```
Input (CSV/Excel)
    ↓
Web Scraping (Playwright)
    ↓
Content Cleaning (BeautifulSoup)
    ↓
AI Extraction (Ollama + Llama 3.2)
    ↓
Quality Scoring
    ↓
PostgreSQL Database
    ↓
Export / API
```

## Database Schema

### Main Tables

- **nbfc_master** - Extracted NBFC data
- **extraction_history** - Audit trail
- **review_queue** - Low-confidence items
- **validation_log** - Human corrections
- **processing_stats** - System metrics

### Example Queries
```sql
-- Find all MSME-focused NBFCs
SELECT nbfc_name, description
FROM nbfc_master
WHERE lending_focus @> '[{"category": "MSME"}]'::jsonb;

-- Get high-confidence NBFCs
SELECT * FROM high_confidence_nbfcs;

-- View review queue
SELECT * FROM nbfcs_needing_review;
```

## Performance

- **Speed**: ~30-45 seconds per NBFC
- **Accuracy**: 75-85% (tested on 100 NBFCs)
- **Throughput**: 1,000-2,000 NBFCs per day (with 10 workers)

## Project Structure
```
nbfc_intelligence_system/
├── config/           # Configuration
├── database/         # Database schema and operations
├── scraping/         # Web scraping modules
├── extraction/       # LLM extraction
├── processing/       # CSV handling and pipeline
├── quality/          # Quality assurance
├── cli/             # Interactive interface
├── scripts/         # Setup and utility scripts
├── data/            # Input/output files
└── docs/            # Documentation
```

## Troubleshooting

### Database Connection Failed
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -h localhost -U nbfc_user -d nbfc_intelligence
```

### Ollama Not Working
```bash
# Start Ollama server
ollama serve

# Check if model exists
ollama list

# Pull model if needed
ollama pull llama3.2:3b
```

### Scraping Errors
- Check internet connection
- Verify website is accessible
- Increase timeout in .env

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

## License

MIT License

## Support

For issues and questions:
- GitHub Issues: <repo-url>/issues
- Email: support@example.com