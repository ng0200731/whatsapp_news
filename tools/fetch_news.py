"""
News fetching tool
Fetches news articles from NewsAPI based on keyword list queries
"""
import os
import sys
import json
import requests
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent))
import db_keyword_list

# Load environment variables
load_dotenv()

NEWS_API_KEY = os.getenv('NEWS_API_KEY')
NEWS_API_URL = 'https://newsapi.org/v2/everything'

def parse_simple_query(query_json):
    """Parse simple text query into NewsAPI parameters"""
    if query_json.get('type') == 'simple':
        return {'q': query_json.get('text', '')}
    return {}

def parse_complex_query(query_json):
    """Parse complex query JSON into NewsAPI query string"""
    # TODO: Implement complex query parsing for AND/OR/NOT operators
    # For now, return simple text query
    if query_json.get('type') == 'simple':
        return {'q': query_json.get('text', '')}
    return {'q': ''}

def fetch_news_for_keyword_list(keyword_list_id, days_back=7, max_results=20):
    """
    Fetch news articles for a keyword list

    Args:
        keyword_list_id: ID of the keyword list
        days_back: Number of days to look back for news (default: 7)
        max_results: Maximum number of articles to fetch (default: 20)

    Returns:
        List of article dictionaries with keys: title, url, source, published_at, content
    """
    if not NEWS_API_KEY or NEWS_API_KEY == 'your_newsapi_key_here':
        raise ValueError("NEWS_API_KEY not configured in .env file")

    # Get keyword list from database
    keyword_list = db_keyword_list.get_keyword_list(keyword_list_id)
    if not keyword_list:
        raise ValueError(f"Keyword list {keyword_list_id} not found")

    # Parse query
    query_params = parse_complex_query(keyword_list['query_json'])

    # Calculate date range
    to_date = datetime.now()
    from_date = to_date - timedelta(days=days_back)

    # Build API request
    params = {
        'apiKey': NEWS_API_KEY,
        'from': from_date.strftime('%Y-%m-%d'),
        'to': to_date.strftime('%Y-%m-%d'),
        'language': 'en',
        'sortBy': 'publishedAt',
        'pageSize': max_results,
        **query_params
    }

    try:
        response = requests.get(NEWS_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get('status') != 'ok':
            raise Exception(f"NewsAPI error: {data.get('message', 'Unknown error')}")

        articles = []
        for article in data.get('articles', []):
            articles.append({
                'title': article.get('title', ''),
                'url': article.get('url', ''),
                'source': article.get('source', {}).get('name', ''),
                'published_at': article.get('publishedAt', ''),
                'content': article.get('description', '') or article.get('content', ''),
                'keyword_list_id': keyword_list_id
            })

        return articles

    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch news: {str(e)}")

def save_articles_to_db(articles):
    """
    Save fetched articles to database

    Args:
        articles: List of article dictionaries

    Returns:
        Number of articles saved
    """
    from db_helper import get_db_connection

    saved_count = 0
    with get_db_connection() as conn:
        cursor = conn.cursor()

        for article in articles:
            try:
                cursor.execute("""
                    INSERT INTO news_articles
                    (keyword_list_id, title, url, source, published_at, content)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    article['keyword_list_id'],
                    article['title'],
                    article['url'],
                    article['source'],
                    article['published_at'],
                    article['content']
                ))
                saved_count += 1
            except Exception:
                # Skip duplicates (unique constraint on url)
                continue

        conn.commit()

    return saved_count

def fetch_and_save_news(keyword_list_id, days_back=7, max_results=20):
    """
    Fetch news and save to database in one operation

    Args:
        keyword_list_id: ID of the keyword list
        days_back: Number of days to look back
        max_results: Maximum number of articles

    Returns:
        Dictionary with status and counts
    """
    try:
        articles = fetch_news_for_keyword_list(keyword_list_id, days_back, max_results)
        saved_count = save_articles_to_db(articles)

        return {
            'success': True,
            'fetched': len(articles),
            'saved': saved_count,
            'skipped': len(articles) - saved_count
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

if __name__ == "__main__":
    # Test with keyword list ID 1
    if len(sys.argv) > 1:
        list_id = int(sys.argv[1])
    else:
        print("Usage: py fetch_news.py <keyword_list_id>")
        sys.exit(1)

    result = fetch_and_save_news(list_id)
    print(json.dumps(result, indent=2))
