"""Core utility functions for article processing and data extraction"""
import logging
import trafilatura
from hashlib import sha256
from typing import List, Dict, Any, Optional
from docling.document_converter import DocumentConverter
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv

from app.models import InvestmentRelationship, InvestmentRelationships, EnrichedRelationship
from app.prompts import get_investment_filter_prompt, get_extraction_prompt
from app.clients import SerpClient, TechCrunchClient
from app.constants import (
    DEFAULT_MODEL,
    EXTRACTION_TEMPERATURE,
    FILTER_TEMPERATURE,
    MAX_CONTENT_LENGTH,
    OVERFETCH_MULTIPLIER,
    Messages
)

load_dotenv()
logger = logging.getLogger(__name__)

_converter: Optional[DocumentConverter] = None

def get_converter() -> DocumentConverter:
    """Lazy initialization of DocumentConverter"""
    global _converter
    if _converter is None:
        _converter = DocumentConverter()
    return _converter

def is_investment_article(article_title: str, article_description: str) -> bool:
    """Use OpenAI to determine if article is about actual investment/funding"""
    llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=FILTER_TEMPERATURE)
    prompt = get_investment_filter_prompt()
    chain = prompt | llm
    
    try:
        result = chain.invoke({"title": article_title, "description": article_description})
        return result.content.strip().lower() == 'true'
    except Exception as e:
        logger.warning(f"Error checking article relevance: {e}")
        return False

def fetch_article_content(article_url: str) -> str:
    """Fetch full article content from URL using Docling"""
    try:
        logger.info(f"Fetching content with Docling: {article_url}")
        result = get_converter().convert(article_url)
        
        if result.document:
            return result.document.export_to_markdown()
        return ""
    except Exception as e:
        logger.warning(f"Docling extraction failed: {e}, trying trafilatura...")
        
        try:
            with TechCrunchClient() as client:
                html = client.fetch_article_html(article_url)
                if html:
                    extracted = trafilatura.extract(html)
                    return extracted or ""
            return ""
        except Exception as e2:
            logger.error(f"All extraction methods failed: {e2}")
            return ""

def extract_investor_investee_with_langchain(
    article_text: str, 
    article_title: str, 
    article_link: str
) -> List[Dict[str, Any]]:
    """Use LangChain with OpenAI to extract investor-investee relationships"""
    logger.info(f"Analyzing article: {article_title[:50]}...")
    
    llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=EXTRACTION_TEMPERATURE)
    parser = JsonOutputParser(pydantic_object=InvestmentRelationships)
    prompt = get_extraction_prompt()
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({
            "title": article_title,
            "content": article_text[:MAX_CONTENT_LENGTH],
            "format_instructions": parser.get_format_instructions()
        })
        
        relationships = result.get('relationships', [])
        for rel in relationships:
            rel['article_link'] = article_link
        
        return relationships
        
    except Exception as e:
        logger.error(f"LangChain extraction error: {e}")
        return []

def enrich_with_linkedin_urls(relationships: List[Dict[str, Any]]) -> List[EnrichedRelationship]:
    """Enrich relationships with LinkedIn URLs"""
    logger.info(Messages.ENRICHING_URLS)
    
    enriched: List[EnrichedRelationship] = []
    
    with SerpClient() as serp_client:
        for rel in relationships:
            investor_arr = rel.get('investor_name', [])
            investee_name = rel.get('investee_name', '')
            
            logger.info(Messages.searching_urls(investor_arr, investee_name))
            
            investor_urls = serp_client.search_linkedin_batch(investor_arr)
            investee_url = serp_client.search_linkedin(investee_name).linkedin_url
            
            enriched_rel = EnrichedRelationship(
                investor_name=investor_arr,
                investor_linkedin_url=investor_urls,
                investee_name=investee_name,
                investee_linkedin_url=investee_url,
                article_link=rel.get('article_link', '')
            )
            
            enriched.append(enriched_rel)
    
    return enriched


def fetch_techcrunch_articles(
    num_articles: int = 10, 
    filter_investments: bool = True
) -> List[Dict[str, Any]]:
    """Fetch TechCrunch articles from RSS feed with optional investment filtering"""
    print(Messages.FETCHING_ARTICLES)
    
    articles: List[Dict[str, Any]] = []
    seen: set = set()
    
    with TechCrunchClient() as tc_client:
        entries = tc_client.fetch_rss_entries(limit=num_articles * OVERFETCH_MULTIPLIER)
        
        if not entries:
            print("  No RSS entries found")
            return articles
        
        print(f"  Found {len(entries)} RSS entries, scanning for investment articles...")
        
        for entry in entries:
            title = entry.get("title", "")
            link = entry.get("link", "")
            summary = entry.get("summary", "")
            pub_date = entry.get("pub_date", "")
            
            # Filter by investment relevance
            if filter_investments:
                is_investment = is_investment_article(title, summary)
                if not is_investment:
                    print(f"  ✗ Skipped: {title[:50]}...")
                    continue
                print(f"  ✓ Investment: {title[:50]}...")
            
            # Fetch full article content
            try:
                html = tc_client.fetch_article_html(link)
                if not html:
                    continue
                
                extracted = trafilatura.extract(html)
                if not extracted:
                    continue
                
                # Deduplicate by content hash
                content_hash = sha256(extracted.encode()).hexdigest()
                if content_hash in seen:
                    continue
                seen.add(content_hash)
                
                articles.append({
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "content": extracted,
                    "pub_date": pub_date,
                    "hash": content_hash
                })
                
                if len(articles) >= num_articles:
                    break
                    
            except Exception as e:
                print(f"  ⚠️ Failed: {title[:40]}... | {e}")
    
    print(f"  Fetched {len(articles)} investment article(s)")
    return articles