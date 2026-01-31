"""HTTP clients for external API calls"""
import os
import re
import httpx
import feedparser
import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from app.constants import (
    SERP_API_BASE_URL,
    TECHCRUNCH_RSS_URL,
    LINKEDIN_COMPANY_BASE_URL,
    DEFAULT_USER_AGENT,
    DEFAULT_TIMEOUT,
    COMPANY_SUFFIXES
)

logger = logging.getLogger(__name__)


@dataclass
class LinkedInResult:
    """Result from LinkedIn URL search"""
    company_name: str
    linkedin_url: str
    source: str  # 'serp' or 'fallback'


class SerpClient:
    """Client for SERP API calls"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('SERP_API_KEY')
        self.base_url = SERP_API_BASE_URL
        self._client: Optional[httpx.Client] = None
    
    def __enter__(self):
        self._client = httpx.Client(
            timeout=DEFAULT_TIMEOUT,
            headers={"User-Agent": DEFAULT_USER_AGENT}
        )
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            self._client.close()
    
    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(
                timeout=DEFAULT_TIMEOUT,
                headers={"User-Agent": DEFAULT_USER_AGENT}
            )
        return self._client
    
    def search_linkedin(self, company_name: str) -> LinkedInResult:
        """Search for company LinkedIn URL"""
        if not self.api_key:
            return self._fallback_linkedin_url(company_name)
        
        try:
            params = {
                "q": f"{company_name} linkedin",
                "api_key": self.api_key,
                "engine": "google"
            }
            
            response = self.client.get(self.base_url, params=params)
            data = response.json()
            
            if 'organic_results' in data:
                for result in data['organic_results'][:5]:
                    link = result.get('link', '')
                    if 'linkedin.com/company/' in link:
                        return LinkedInResult(
                            company_name=company_name,
                            linkedin_url=link,
                            source='serp'
                        )
            
            return self._fallback_linkedin_url(company_name)
            
        except Exception as e:
            logger.warning(f"SERP API error for {company_name}: {e}")
            return self._fallback_linkedin_url(company_name)
    
    def _fallback_linkedin_url(self, company_name: str) -> LinkedInResult:
        """Construct likely LinkedIn URL when SERP fails"""
        clean_name = company_name.lower()
        clean_name = re.sub(r'[^\w\s-]', '', clean_name)
        clean_name = re.sub(r'\s+', '-', clean_name.strip())
        
        for suffix in COMPANY_SUFFIXES:
            if clean_name.endswith(suffix):
                clean_name = clean_name[:-len(suffix)]
                break
        
        return LinkedInResult(
            company_name=company_name,
            linkedin_url=f"{LINKEDIN_COMPANY_BASE_URL}/{clean_name}",
            source='fallback'
        )
    
    def search_linkedin_batch(self, company_names: List[str]) -> List[str]:
        """Search LinkedIn URLs for multiple companies"""
        urls = []
        for name in company_names:
            result = self.search_linkedin(name)
            urls.append(result.linkedin_url)
        return urls
    
    def close(self):
        """Close the HTTP client"""
        if self._client:
            self._client.close()
            self._client = None


class TechCrunchClient:
    """Client for fetching TechCrunch articles"""
    
    def __init__(self):
        self.rss_url = TECHCRUNCH_RSS_URL
        self._client: Optional[httpx.Client] = None
    
    def __enter__(self):
        self._client = httpx.Client(
            timeout=DEFAULT_TIMEOUT,
            headers={"User-Agent": DEFAULT_USER_AGENT}
        )
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            self._client.close()
    
    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(
                timeout=DEFAULT_TIMEOUT,
                headers={"User-Agent": DEFAULT_USER_AGENT}
            )
        return self._client
    
    def fetch_rss_entries(self, limit: int = 30) -> List[Dict[str, Any]]:
        """Fetch RSS feed entries"""
        feed = feedparser.parse(self.rss_url)
        
        entries = []
        for entry in feed.entries[:limit]:
            entries.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "summary": entry.get("summary", ""),
                "pub_date": entry.get("published", "")
            })
        
        return entries
    
    def fetch_article_html(self, url: str) -> Optional[str]:
        """Fetch article HTML content"""
        try:
            response = self.client.get(url)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.warning(f"Failed to fetch article: {url} | {e}")
            return None
    
    def close(self):
        """Close the HTTP client"""
        if self._client:
            self._client.close()
            self._client = None