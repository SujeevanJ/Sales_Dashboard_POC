# sample_data/google_sheets_sample.py
"""
Sample Google Sheets data structure for the sales dashboard
This shows the expected format for Google Sheets integration
"""

# Sample Google Sheets URL (publicly accessible)
SAMPLE_GOOGLE_SHEETS_URL = "https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit?usp=sharing"

# Alternative: Create your own Google Sheet with this structure
SAMPLE_SHEET_STRUCTURE = """
Column Headers (Row 1):
- Deal_Name
- Account
- Stage  
- Value
- Close_Date
- Engagement_Score
- Industry
- Health
- Domain

Sample Data Rows:
Enterprise Deal - TechCorp | TechCorp | Proposal | 150000 | 2024-06-15 | 85 | Technology | Good | www.techcorp.com
Mid-Market Deal - DataSystems | DataSystems | Qualification | 75000 | 2024-07-20 | 72 | Software | At Risk | www.datasystems.com
Startup Deal - CloudFirst | CloudFirst | Prospecting | 45000 | 2024-08-10 | 65 | SaaS | Good | www.cloudfirst.com
"""

# Sample Web Scraping URLs
SAMPLE_WEB_URLS = [
    "https://techcrunch.com",
    "https://news.ycombinator.com", 
    "https://www.crunchbase.com",
    "https://www.producthunt.com",
    "https://www.indiehackers.com"
]

def get_sample_sheets_info():
    """
    Returns sample Google Sheets information for testing
    """
    return {
        "url": SAMPLE_GOOGLE_SHEETS_URL,
        "instructions": """
        How to use Google Sheets integration:
        
        1. Use the sample URL above or create your own Google Sheet
        2. Structure your data with columns like: Deal_Name, Account, Stage, Value, etc.
        3. Share the sheet (if private) with a service account
        4. Enter the URL in the sidebar under "Google Sheets" data source
        
        The system will automatically map common column names to the expected format.
        """
    }

def get_sample_web_urls():
    """
    Returns sample web scraping URLs for testing
    """
    return {
        "urls": SAMPLE_WEB_URLS,
        "instructions": """
        How to use Web Scraper integration:
        
        1. Enter URLs in the text area (one per line)
        2. Choose scrape type: Company Info, Market Trends, or Competitor Data
        3. The system will extract business intelligence from these sites
        
        Sample URLs provided include:
        - TechCrunch: Tech industry news and funding
        - Hacker News: Startup and technology discussions  
        - Crunchbase: Company and funding information
        - Product Hunt: New product launches
        - Indie Hackers: Startup stories and revenue data
        """
    }
