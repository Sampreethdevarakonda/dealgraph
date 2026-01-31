"""Main entry point for TechCrunch Investment Scraper"""
import json
import logging
from datetime import datetime
import argparse
from typing import List, Dict, Any
from dotenv import load_dotenv

from app.utility import (
    fetch_article_content,
    extract_investor_investee_with_langchain,
    enrich_with_linkedin_urls,
    fetch_techcrunch_articles
)
from app.models import InvestmentRelationship, InvestmentRelationships, EnrichedRelationship, Article
from app.constants import (
    Messages,
    DEFAULT_NUM_ARTICLES,
    DEFAULT_MAX_PROCESS
)

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='TechCrunch Investment Article Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=Messages.USAGE_EXAMPLES
    )
    parser.add_argument(
        '--fetch-articles', 
        action='store_true',
        help='Fetch articles from TechCrunch RSS feed'
    )
    parser.add_argument(
        '--articles', 
        nargs='+',
        help='List of article URLs to process'
    )
    parser.add_argument(
        '--num-articles', 
        type=int, 
        default=DEFAULT_NUM_ARTICLES,
        help=f'Number of articles to fetch (default: {DEFAULT_NUM_ARTICLES})'
    )
    parser.add_argument(
        '--max-process', 
        type=int, 
        default=DEFAULT_MAX_PROCESS,
        help=f'Max articles to process (default: {DEFAULT_MAX_PROCESS})'
    )
    parser.add_argument(
        '--print-all',
        action='store_true',
        help='Print all enriched results to console (default: only first 3)'
    )
    return parser.parse_args()


def print_header() -> None:
    """Print application header"""
    print(Messages.APP_HEADER)
    print(Messages.APP_TITLE)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
    print(Messages.APP_HEADER)


def process_articles(
    articles: List[Article], 
    max_process: int
) -> List[Dict[str, Any]]:
    """Process articles and extract relationships"""
    all_relationships: List[Dict[str, Any]] = []
    articles_processed = 0
    
    for idx, article in enumerate(articles):
        if articles_processed >= max_process:
            break
        
        logger.info(Messages.processing_article(idx + 1, len(articles), article.title))
        
        # Use pre-fetched content if available, otherwise fetch
        content = (article.content or "") or fetch_article_content(article.link)
        
        if not content and getattr(article, 'summary', ""):
            content = article.summary or ""
        
        if not content:
            logger.warning("Skipping - no content available")
            continue
        
        relationships = extract_investor_investee_with_langchain(
            content,
            article.title,
            article.link
        )
        
        if relationships:
            logger.info(Messages.relationships_found(len(relationships)))
            all_relationships.extend(relationships)
            articles_processed += 1
        else:
            logger.info("No investment relationships found")
    
    return all_relationships


def save_results(
    enriched_data: List[EnrichedRelationship]
) -> str:
    """Save results to JSON file"""
    output_file = f"investment_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    # Convert dataclass objects to dicts
    data_dicts = [rel.to_dict() for rel in enriched_data]
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data_dicts, f, indent=2, ensure_ascii=False)
    
    return output_file


def main() -> List[EnrichedRelationship]:
    """Main execution function"""
    args = parse_args()
    print_header()
    
    articles: List[Article] = []
    
    # Fetch or use provided articles
    if args.fetch_articles:
        fetched = fetch_techcrunch_articles(
            num_articles=args.num_articles, 
            filter_investments=True
        )
        # Normalize to Article dataclass instances
        for a in fetched:
            articles.append(Article(
                title=a.get('title', ''),
                link=a.get('link', ''),
                summary=a.get('summary', ''),
                content=a.get('content', ''),
                pub_date=a.get('pub_date', '')
            ))
    elif args.articles:
        logger.info(f"Processing {len(args.articles)} provided article(s)...")
        for idx, url in enumerate(args.articles, start=1):
            articles.append(Article(
                title=f"User provided article {idx}",
                link=url,
                summary="",
                content="",
                pub_date=""
            ))
    else:
        print(Messages.ERROR_NO_ARGS)
        print(Messages.USAGE_EXAMPLES)
        return []
    
    if not articles:
        print(Messages.ERROR_NO_ARTICLES)
        return []
    
    logger.info(Messages.fetched_count(len(articles)))
    
    # Extract relationships
    all_relationships = process_articles(articles, args.max_process)
    
    if not all_relationships:
        print(Messages.ERROR_NO_RELATIONSHIPS)
        return []
    
    logger.info(Messages.total_extracted(len(all_relationships)))
    
    # Enrich with LinkedIn URLs
    enriched_data = enrich_with_linkedin_urls(all_relationships)
    
    # Save results
    output_file = save_results(enriched_data)
    print(Messages.results_saved(output_file))
    
    # Show console output
    if getattr(args, 'print_all', False):
        print("All Results:")
        all_dicts = [rel.to_dict() for rel in enriched_data]
        print(json.dumps(all_dicts, indent=2))
    else:
        print("Sample Results:")
        sample = [rel.to_dict() for rel in enriched_data[:3]]
        print(json.dumps(sample, indent=2))
    
    return enriched_data

if __name__ == "__main__":
    main()