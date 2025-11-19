"""
Daily Digest Creator
Automatically generates digest from fetched RSS content,
filtering out previously sent articles.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
from generate_digest import generate_digest
from database import DigestDatabase


def load_latest_rss_content() -> Dict[str, List[Dict]]:
    """Load the most recent RSS content JSON file."""
    content_dir = Path("data/raw_content")

    if not content_dir.exists():
        print("❌ No raw content directory found")
        return {}

    # Find most recent JSON file
    json_files = list(content_dir.glob("rss_content_*.json"))

    if not json_files:
        print("❌ No RSS content files found")
        return {}

    latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
    print(f"✓ Loading content from: {latest_file.name}")

    with open(latest_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def filter_sent_articles(
    content: Dict[str, List[Dict]],
    sent_urls: set
) -> Dict[str, List[Dict]]:
    """
    Filter out articles that have already been sent.

    Args:
        content: Dictionary of categorized articles
        sent_urls: Set of URLs that have been sent

    Returns:
        Filtered content dictionary
    """
    filtered = {}
    total_filtered = 0

    for category, articles in content.items():
        filtered_articles = []

        for article in articles:
            url = article.get('link', '')
            if url and url not in sent_urls:
                filtered_articles.append(article)
            else:
                total_filtered += 1

        filtered[category] = filtered_articles

    if total_filtered > 0:
        print(f"✓ Filtered out {total_filtered} previously sent articles")

    return filtered


def create_snippets_from_articles(
    content: Dict[str, List[Dict]],
    max_per_category: int = 2
) -> List[Dict]:
    """
    Convert RSS articles into digest snippets.

    Args:
        content: Dictionary of categorized articles
        max_per_category: Maximum snippets per category

    Returns:
        List of category dictionaries with snippets
    """
    # Category mapping
    category_names = {
        'visual_arts': 'Visual Arts & Interiors',
        'technology': 'Technology',
        'local_politics': 'Local Politics & Activism',
        'socialism': 'Socialism',
        'music': 'Music',
        'cooking': 'Cooking & Restaurants'
    }

    categories = []

    for category_key, articles in content.items():
        if not articles:
            continue

        category_title = category_names.get(category_key, category_key.replace('_', ' ').title())

        # Take top articles (already sorted by priority/score in fetch)
        top_articles = articles[:max_per_category]

        snippets = []
        for article in top_articles:
            # Create simplified snippet from article
            snippet = {
                'title': article.get('title', 'Untitled'),
                'story': article.get('summary', 'No summary available.')[:500],  # Truncate long summaries
                'why_it_matters': 'Fresh content from ' + article.get('source', 'this source'),
                'conversation_starter': f"Did you see {article.get('title', 'this')}?",
                'source_name': article.get('source', 'Unknown'),
                'source_url': article.get('link', '#'),  # Use actual article URL
                'link': article.get('link', '#')  # Store for tracking sent articles
            }
            snippets.append(snippet)

        if snippets:
            categories.append({
                'title': category_title,
                'snippets': snippets
            })

    return categories


def create_daily_digest():
    """
    Main function to create daily digest with duplicate prevention.
    """
    print("\n📰 Creating Daily Digest\n")
    print("=" * 60)

    # Initialize database
    db = DigestDatabase()
    if not db.connect():
        print("❌ Could not connect to database")
        return None

    db.initialize_schema()

    # Get previously sent article URLs (last 14 days)
    sent_urls = db.get_sent_article_urls(days_back=14)
    print(f"📝 Tracking {len(sent_urls)} previously sent articles")

    # Load latest RSS content
    content = load_latest_rss_content()

    if not content:
        print("❌ No content to process")
        db.close()
        return None

    # Filter out sent articles
    filtered_content = filter_sent_articles(content, sent_urls)

    # Count available articles
    total_articles = sum(len(articles) for articles in filtered_content.values())
    print(f"✓ Found {total_articles} new articles to curate")

    if total_articles == 0:
        print("⚠️  No new articles available for digest")
        db.close()
        return None

    # Create snippets from filtered articles
    categories = create_snippets_from_articles(filtered_content, max_per_category=2)

    if not categories:
        print("❌ Could not create any snippets")
        db.close()
        return None

    # Generate digest data
    digest_data = {
        'title': f"Jack of All Trades - {datetime.now().strftime('%B %d, %Y')}",
        'date': datetime.now().strftime("%A, %B %d, %Y"),
        'categories': categories
    }

    # Generate HTML digest
    output_file = generate_digest(digest_data, store_in_db=True)

    # Extract all articles for tracking
    all_articles = []
    for category in categories:
        for snippet in category['snippets']:
            all_articles.append({
                'link': snippet.get('source_url') or snippet.get('link'),
                'title': snippet.get('title'),
                'source': snippet.get('source_name')
            })

    # Mark articles as sent (will be used after email is confirmed sent)
    # Store the articles list for send_email.py to use
    articles_file = Path("output/sent_articles.json")
    with open(articles_file, 'w', encoding='utf-8') as f:
        json.dump({
            'newsletter_id': digest_data.get('newsletter_id', ''),
            'articles': all_articles
        }, f, indent=2)

    print(f"\n✓ Saved articles list for tracking: {articles_file}")

    db.close()

    print(f"\n✨ Daily digest created successfully!")
    print(f"📂 {output_file}")
    print(f"📊 Includes {len(all_articles)} articles from {len(categories)} categories")

    return output_file


if __name__ == "__main__":
    create_daily_digest()
