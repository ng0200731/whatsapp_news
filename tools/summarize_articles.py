"""
Article summarization tool
Uses Claude API to summarize news articles
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from anthropic import Anthropic

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent))
from db_helper import get_db_connection

# Load environment variables
load_dotenv()

ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')

def get_articles_by_ids(article_ids):
    """Fetch articles from database by IDs"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        placeholders = ','.join('?' * len(article_ids))
        cursor.execute(f"""
            SELECT id, title, url, source, published_at, content
            FROM news_articles
            WHERE id IN ({placeholders})
        """, article_ids)
        return [dict(row) for row in cursor.fetchall()]

def get_articles_by_keyword_list(keyword_list_id, limit=10):
    """Fetch recent articles for a keyword list"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, title, url, source, published_at, content
            FROM news_articles
            WHERE keyword_list_id = ?
            ORDER BY fetched_at DESC
            LIMIT ?
        """, (keyword_list_id, limit))
        return [dict(row) for row in cursor.fetchall()]

def summarize_single_article(article, max_tokens=150):
    """
    Summarize a single article using Claude

    Args:
        article: Dictionary with title, content, source
        max_tokens: Maximum tokens for summary

    Returns:
        Summary text
    """
    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == 'your_claude_api_key_here':
        raise ValueError("ANTHROPIC_API_KEY not configured in .env file")

    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""Summarize this news article in 2-3 concise sentences:

Title: {article['title']}
Source: {article['source']}
Content: {article['content']}

Provide a clear, factual summary focusing on the key points."""

    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )

        return message.content[0].text

    except Exception as e:
        raise Exception(f"Failed to summarize article: {str(e)}")

def create_digest_from_articles(articles, keyword_list_name="News"):
    """
    Create a combined digest from multiple articles

    Args:
        articles: List of article dictionaries
        keyword_list_name: Name of the keyword list

    Returns:
        Formatted digest text
    """
    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == 'your_claude_api_key_here':
        raise ValueError("ANTHROPIC_API_KEY not configured in .env file")

    if not articles:
        return "No articles to summarize."

    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    # Build article list for Claude
    articles_text = "\n\n".join([
        f"Article {i+1}:\nTitle: {article['title']}\nSource: {article['source']}\nContent: {article['content']}"
        for i, article in enumerate(articles[:10])  # Limit to 10 articles
    ])

    prompt = f"""Create a news digest from these articles about "{keyword_list_name}".

{articles_text}

Format the digest as:
1. A brief overview paragraph (2-3 sentences) summarizing the main themes
2. Key highlights as bullet points (3-5 points)
3. Keep it concise and professional

Focus on the most important information and trends."""

    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        digest = message.content[0].text

        # Add article links at the end
        digest += "\n\n---\n\nRead more:\n"
        for i, article in enumerate(articles[:10], 1):
            digest += f"{i}. {article['title']} - {article['source']}\n   {article['url']}\n"

        return digest

    except Exception as e:
        raise Exception(f"Failed to create digest: {str(e)}")

def summarize_and_save(article_ids):
    """
    Summarize articles and save summaries to database

    Args:
        article_ids: List of article IDs to summarize

    Returns:
        Number of articles summarized
    """
    articles = get_articles_by_ids(article_ids)
    summarized_count = 0

    with get_db_connection() as conn:
        cursor = conn.cursor()

        for article in articles:
            try:
                summary = summarize_single_article(article)
                cursor.execute("""
                    UPDATE news_articles
                    SET summary = ?
                    WHERE id = ?
                """, (summary, article['id']))
                summarized_count += 1
            except Exception as e:
                print(f"Failed to summarize article {article['id']}: {e}")
                continue

        conn.commit()

    return summarized_count

def generate_digest_for_keyword_list(keyword_list_id, limit=10):
    """
    Generate a digest for a keyword list

    Args:
        keyword_list_id: ID of the keyword list
        limit: Maximum number of articles to include

    Returns:
        Dictionary with digest text and article count
    """
    import db_keyword_list

    keyword_list = db_keyword_list.get_keyword_list(keyword_list_id)
    if not keyword_list:
        raise ValueError(f"Keyword list {keyword_list_id} not found")

    articles = get_articles_by_keyword_list(keyword_list_id, limit)

    if not articles:
        return {
            'success': False,
            'error': 'No articles found for this keyword list'
        }

    try:
        digest = create_digest_from_articles(articles, keyword_list['name'])
        return {
            'success': True,
            'digest': digest,
            'article_count': len(articles)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

if __name__ == "__main__":
    # Test digest generation
    if len(sys.argv) > 1:
        list_id = int(sys.argv[1])
        result = generate_digest_for_keyword_list(list_id)
        if result['success']:
            print(f"Digest ({result['article_count']} articles):\n")
            print(result['digest'])
        else:
            print(f"Error: {result['error']}")
    else:
        print("Usage: py summarize_articles.py <keyword_list_id>")
