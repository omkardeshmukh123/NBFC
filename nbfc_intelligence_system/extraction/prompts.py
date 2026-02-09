"""
LLM prompts for data extraction
"""

from config.settings import settings

# Company Overview Prompt
COMPANY_OVERVIEW_PROMPT = """
You are analyzing an NBFC (Non-Banking Financial Company) website in India.

Extract the following information from the text below:

1. DESCRIPTION: What does this NBFC do? Write 2-3 clear, concise sentences summarizing their main business.
2. ESTABLISHED_YEAR: When was the company established? (format: YYYY, e.g., 2015)
3. HEADQUARTERS: Where is the company headquartered? (City and State, e.g., "Mumbai, Maharashtra")

IMPORTANT RULES:
- Extract ONLY information that is explicitly stated in the text
- If information is not found, write "Not mentioned"
- Be precise and factual
- No assumptions or inferences

Website Text:
{content}

Respond in this EXACT JSON format (no extra text before or after):
{{
  "description": "...",
  "established_year": "...",
  "headquarters": "..."
}}
"""

# Lending Focus Prompt (MOST IMPORTANT)
LENDING_FOCUS_PROMPT = """
You are analyzing an NBFC (Non-Banking Financial Company) website in India.

Identify the PRIMARY lending focus areas of this NBFC from the text below.

CATEGORIES TO IDENTIFY:
- MSME (Micro, Small & Medium Enterprises)
- Rural (Rural areas, villages)
- Agriculture (Farming, crop loans)
- EV (Electric Vehicle financing)
- Semi-urban (Tier-2, Tier-3 cities, small towns)
- Urban (Metro cities, Tier-1 cities)
- Gold Loans
- Housing (Home loans, mortgages)
- Consumer Durables (appliances, electronics)
- Healthcare (Medical equipment, hospital loans)
- Education (Student loans, education financing)
- Working Capital (Business working capital)
- Equipment Financing (Machinery, asset financing)
- Two-Wheeler (Bike, scooter loans)
- Commercial Vehicle (Truck, taxi financing)
- Other (specify if it's something different)

GUIDELINES:
- Look for phrases like "specialize in", "focus on", "primarily serve", "dedicated to"
- Tier-2/Tier-3 cities = Semi-urban
- Small businesses = MSME
- Can select multiple categories if applicable
- For each category, provide EVIDENCE (exact quote from text)
- Mark confidence level: High (explicit mention), Medium (implied), Low (unclear)

Website Text:
{content}

Respond in this EXACT JSON format:
{{
  "lending_focus": [
    {{
      "category": "MSME",
      "confidence": "High",
      "evidence": "exact quote from text showing MSME focus"
    }},
    {{
      "category": "Semi-urban",
      "confidence": "Medium",
      "evidence": "mentions tier-2 and tier-3 cities"
    }}
  ]
}}

If no clear lending focus is found, return an empty array: {{"lending_focus": []}}
"""

# Products Prompt
PRODUCTS_PROMPT = """
You are analyzing an NBFC (Non-Banking Financial Company) website in India.

Extract the loan products and financial services offered by this NBFC.

LOOK FOR:
- Product names (e.g., "Business Loan", "Gold Loan")
- Loan amounts/ranges (e.g., "₹5L to ₹2Cr")
- Interest rates (e.g., "12-16% p.a.")
- Loan tenure/duration (e.g., "12-36 months")
- Eligibility criteria (if mentioned)
- Special features (if mentioned)

Website Text:
{content}

RULES:
- Extract only clearly stated products
- Include specific details when available
- If no details available, just list product name
- Maximum 10 products (list most important ones)

Respond in this EXACT JSON format:
{{
  "products": [
    {{
      "name": "Business Loan",
      "loan_amount": "₹5L to ₹2Cr",
      "interest_rate": "12-16% p.a.",
      "tenure": "12-36 months",
      "features": "Quick disbursement, minimal documentation"
    }},
    {{
      "name": "Gold Loan",
      "loan_amount": "Up to ₹1Cr",
      "interest_rate": "Not mentioned",
      "tenure": "3-24 months",
      "features": "Not mentioned"
    }}
  ]
}}

If no products found, return empty array: {{"products": []}}
"""

# Investors Prompt
INVESTORS_PROMPT = """
You are analyzing an NBFC (Non-Banking Financial Company) website in India.

Identify investors, lenders, and funding sources for this NBFC.

LOOK FOR:
- Banks providing funding (e.g., "HDFC Bank", "SBI")
- Parent companies (e.g., "Bajaj Finserv")
- Private equity investors (e.g., "Sequoia Capital")
- Venture capital firms
- Government institutions (e.g., "SIDBI", "NABARD")
- Strategic partners
- Promoters/Founders (if mentioned)

Website Text:
{content}

RULES:
- Extract only explicitly mentioned names
- Categorize by type (banks, PE investors, parent company, etc.)
- If not found, use empty arrays/strings

Respond in this EXACT JSON format:
{{
  "investors": {{
    "banks": ["HDFC Bank", "SBI"],
    "pe_investors": ["Sequoia Capital"],
    "parent_company": "Bajaj Finserv",
    "government": ["SIDBI"],
    "other": []
  }}
}}

If no investors found, return: {{"investors": {{"banks": [], "pe_investors": [], "parent_company": "", "government": [], "other": []}}}}
"""

def get_company_overview_prompt(content: str) -> str:
    """Get formatted company overview prompt"""
    # Limit content length
    content = content[:6000]
    return COMPANY_OVERVIEW_PROMPT.format(content=content)

def get_lending_focus_prompt(content: str) -> str:
    """Get formatted lending focus prompt"""
    content = content[:6000]
    return LENDING_FOCUS_PROMPT.format(content=content)

def get_products_prompt(content: str) -> str:
    """Get formatted products prompt"""
    content = content[:6000]
    return PRODUCTS_PROMPT.format(content=content)

def get_investors_prompt(content: str) -> str:
    """Get formatted investors prompt"""
    content = content[:6000]
    return INVESTORS_PROMPT.format(content=content)