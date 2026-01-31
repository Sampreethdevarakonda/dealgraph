"""Constants and messages for the TechCrunch Investment Scraper"""
from enum import Enum

# API Configuration
SERP_API_BASE_URL = "https://serpapi.com/search"
TECHCRUNCH_RSS_URL = "https://techcrunch.com/category/venture/feed/"
LINKEDIN_COMPANY_BASE_URL = "https://www.linkedin.com/company"

# LLM Configuration
DEFAULT_MODEL = "gpt-4o-mini"
EXTRACTION_TEMPERATURE = 0.3
FILTER_TEMPERATURE = 0.0
MAX_CONTENT_LENGTH = 8000

# Processing Limits
DEFAULT_NUM_ARTICLES = 20
DEFAULT_MAX_PROCESS = 5
OVERFETCH_MULTIPLIER = 10  # Fetch 10x to find investment articles

# Company suffixes to strip from LinkedIn URL generation
COMPANY_SUFFIXES = ['-inc', '-llc', '-ltd', '-corp', '-corporation']


class LogLevel(Enum):
    """Log level enumeration"""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    SUCCESS = "SUCCESS"

# HTTP Configuration
DEFAULT_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
DEFAULT_TIMEOUT = 15

class Messages:
    """Centralized message strings"""
    
    # Header messages
    APP_HEADER = "=" * 60
    APP_TITLE = "TechCrunch Investment Article Scraper (LangChain Edition)"
    
    # Error messages
    ERROR_NO_ARGS = "\nError: You must either use --fetch-articles or provide --articles URLs"
    ERROR_NO_ARTICLES = "No articles found. Please check your internet connection."
    ERROR_NO_RELATIONSHIPS = "\nNo investment relationships found in articles."
    
    # Usage examples
    USAGE_EXAMPLES = """
Examples:
  python main.py --fetch-articles
  python main.py --articles https://techcrunch.com/article1 https://techcrunch.com/article2
"""
    
    # Progress messages
    FETCHING_ARTICLES = "Fetching TechCrunch articles..."
    ENRICHING_URLS = "\nEnriching with LinkedIn URLs..."
    
    # Status templates
    @staticmethod
    def article_found(title: str) -> str:
        return f"✓ Investment: {title[:60]}..."
    
    @staticmethod
    def article_skipped(title: str) -> str:
        return f"✗ Skipped: {title[:60]}..."
    
    @staticmethod
    def processing_article(idx: int, total: int, title: str) -> str:
        return f"\n[{idx}/{total}] Processing: {title[:60]}..."
    
    @staticmethod
    def fetched_count(count: int) -> str:
        return f"\nFetched {count} articles"
    
    @staticmethod
    def relationships_found(count: int) -> str:
        return f"  Found {count} relationship(s)"
    
    @staticmethod
    def total_extracted(count: int) -> str:
        return f"\n\nTotal relationships extracted: {count}"
    
    @staticmethod
    def results_saved(filename: str) -> str:
        return f"\n{'=' * 60}\nResults saved to: {filename}\n{'=' * 60}\n"
    
    @staticmethod
    def searching_urls(investors: list, investee: str) -> str:
        return f"  Searching URLs for: {investors} -> {investee}"
    
    @staticmethod
    def fetch_failed(title: str, error: str) -> str:
        return f"Failed: {title[:50]} | {error}"