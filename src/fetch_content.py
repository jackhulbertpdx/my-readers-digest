"""
RSS Feed Content Fetcher
Fetches content from RSS feeds for the weekly digest.
Prioritizes sources based on user feedback scores.
"""

import feedparser
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from database import DigestDatabase


# RSS Feed Sources organized by category
# Expanded from CLAUDE.md to include all 50+ sources
RSS_SOURCES = {
    "visual_arts": [
        # Websites
        {
            "name": "The Pudding",
            "url": "https://pudding.cool/feed.xml",
            "category": "visual_arts"
        },
        {
            "name": "Dezeen",
            "url": "https://www.dezeen.com/feed/",
            "category": "visual_arts"
        },
        {
            "name": "It's Nice That",
            "url": "https://www.itsnicethat.com/feed/latest",
            "category": "visual_arts"
        },
        {
            "name": "Kottke.org",
            "url": "https://feeds.kottke.org/main",
            "category": "visual_arts"
        },
        {
            "name": "Walker Art Center",
            "url": "https://walkerart.org/magazine/feed",
            "category": "visual_arts"
        },
        {
            "name": "Hyperallergic",
            "url": "https://hyperallergic.com/feed/",
            "category": "visual_arts"
        },
        {
            "name": "e-flux",
            "url": "https://www.e-flux.com/feed/",
            "category": "visual_arts"
        },
        {
            "name": "Frieze Magazine",
            "url": "https://www.frieze.com/feed",
            "category": "visual_arts"
        },
        {
            "name": "Architectural Record",
            "url": "https://www.architecturalrecord.com/rss",
            "category": "visual_arts"
        },
        {
            "name": "Failed Architecture",
            "url": "https://failedarchitecture.com/feed/",
            "category": "visual_arts"
        },
        {
            "name": "Places Journal",
            "url": "https://placesjournal.org/feed/",
            "category": "visual_arts"
        },
        {
            "name": "MOLD Magazine",
            "url": "https://thisismold.com/feed",
            "category": "visual_arts"
        },
        {
            "name": "Apartamento",
            "url": "https://www.apartamentomagazine.com/feed/",
            "category": "visual_arts"
        },
        # Podcasts
        {
            "name": "99% Invisible (Podcast)",
            "url": "https://feeds.99percentinvisible.org/99percentinvisible",
            "category": "visual_arts"
        },
        {
            "name": "The Jealous Curator (Podcast)",
            "url": "https://feeds.soundcloud.com/users/soundcloud:users:38818373/sounds.rss",
            "category": "visual_arts"
        },
        {
            "name": "Design Matters (Podcast)",
            "url": "https://feeds.megaphone.fm/designmatters",
            "category": "visual_arts"
        },
    ],
    "technology": [
        # Websites
        {
            "name": "The Verge",
            "url": "https://www.theverge.com/rss/index.xml",
            "category": "technology"
        },
        {
            "name": "Platformer",
            "url": "https://www.platformer.news/feed",
            "category": "technology"
        },
        {
            "name": "Import AI",
            "url": "https://jack-clark.net/feed/",
            "category": "technology"
        },
        {
            "name": "The Batch",
            "url": "https://www.deeplearning.ai/the-batch/feed/",
            "category": "technology"
        },
        {
            "name": "Benn Stancil",
            "url": "https://benn.substack.com/feed",
            "category": "technology"
        },
        # Podcasts
        {
            "name": "Hard Fork (Podcast)",
            "url": "https://feeds.simplecast.com/l2i9YnTd",
            "category": "technology"
        },
        {
            "name": "Ezra Klein Show (Podcast)",
            "url": "https://feeds.simplecast.com/82FI35Px",
            "category": "technology"
        },
        {
            "name": "My Climate Journey (Podcast)",
            "url": "https://feeds.simplecast.com/6lpPGhJL",
            "category": "technology"
        },
    ],
    "local_politics": [
        {
            "name": "San Francisco Standard",
            "url": "https://sfstandard.com/feed/",
            "category": "local_politics"
        },
        {
            "name": "Mission Local",
            "url": "https://missionlocal.org/feed/",
            "category": "local_politics"
        },
        {
            "name": "Willamette Week",
            "url": "https://www.wweek.com/feeds/news/",
            "category": "local_politics"
        },
        {
            "name": "Portland Mercury",
            "url": "https://www.portlandmercury.com/portland/Rss.xml",
            "category": "local_politics"
        },
        {
            "name": "The Frontier",
            "url": "https://www.readfrontier.org/feed/",
            "category": "local_politics"
        },
        {
            "name": "Reno Gazette Journal",
            "url": "https://www.rgj.com/arc/outboundfeeds/rss/",
            "category": "local_politics"
        },
    ],
    "socialism": [
        # Websites
        {
            "name": "Jacobin Magazine",
            "url": "https://jacobin.com/feed",
            "category": "socialism"
        },
        {
            "name": "Current Affairs",
            "url": "https://www.currentaffairs.org/feed/",
            "category": "socialism"
        },
        {
            "name": "Dissent Magazine",
            "url": "https://www.dissentmagazine.org/feed",
            "category": "socialism"
        },
        {
            "name": "Guernica Magazine",
            "url": "https://www.guernicamag.com/feed/",
            "category": "socialism"
        },
        {
            "name": "n+1 Magazine",
            "url": "https://www.nplusonemag.com/feed/",
            "category": "socialism"
        },
        {
            "name": "The Baffler",
            "url": "https://thebaffler.com/feed",
            "category": "socialism"
        },
        {
            "name": "Commune Magazine",
            "url": "https://communemag.com/feed/",
            "category": "socialism"
        },
        # Podcasts
        {
            "name": "The Dig (Podcast)",
            "url": "https://feeds.blubrry.com/feeds/thedig.xml",
            "category": "socialism"
        },
        {
            "name": "Citations Needed (Podcast)",
            "url": "https://citationsneeded.libsyn.com/rss",
            "category": "socialism"
        },
        {
            "name": "RevLeft Radio (Podcast)",
            "url": "https://revolutionaryleftradio.libsyn.com/rss",
            "category": "socialism"
        },
        {
            "name": "Economic Update (Podcast)",
            "url": "https://www.democracyatwork.info/economicupdate_feed",
            "category": "socialism"
        },
        {
            "name": "Upstream (Podcast)",
            "url": "https://feeds.fireside.fm/upstreampodcast/rss",
            "category": "socialism"
        },
        {
            "name": "Deconstructed (Podcast)",
            "url": "https://feeds.theintercept.com/deconstructed",
            "category": "socialism"
        },
    ],
    "music": [
        # Websites
        {
            "name": "Brooklyn Vegan",
            "url": "https://www.brooklynvegan.com/feed/",
            "category": "music"
        },
        {
            "name": "Pitchfork",
            "url": "https://pitchfork.com/rss/news/",
            "category": "music"
        },
        {
            "name": "Resident Advisor",
            "url": "https://ra.co/feed/news.xml",
            "category": "music"
        },
        {
            "name": "Bandcamp Daily",
            "url": "https://daily.bandcamp.com/feed",
            "category": "music"
        },
        {
            "name": "The Quietus",
            "url": "https://thequietus.com/feed",
            "category": "music"
        },
        {
            "name": "Tiny Mix Tapes",
            "url": "https://www.tinymixtapes.com/rss.xml",
            "category": "music"
        },
        {
            "name": "The Wire Magazine",
            "url": "https://www.thewire.co.uk/rss",
            "category": "music"
        },
        {
            "name": "XLR8R",
            "url": "https://www.xlr8r.com/feed/",
            "category": "music"
        },
        {
            "name": "Fact Magazine",
            "url": "https://www.factmag.com/feed/",
            "category": "music"
        },
        # Podcasts
        {
            "name": "Song Exploder (Podcast)",
            "url": "https://feeds.simplecast.com/zU4r_jCL",
            "category": "music"
        },
        {
            "name": "Turned Out A Punk (Podcast)",
            "url": "https://feeds.megaphone.fm/turnedoutapunk",
            "category": "music"
        },
        {
            "name": "Resident Advisor Exchange (Podcast)",
            "url": "https://ra.co/xml/podcast.xml",
            "category": "music"
        },
    ],
    "cooking": [
        # Websites
        {
            "name": "Serious Eats",
            "url": "https://www.seriouseats.com/feed/rss",
            "category": "cooking"
        },
        {
            "name": "Eater",
            "url": "https://www.eater.com/rss/index.xml",
            "category": "cooking"
        },
        {
            "name": "Just One Cookbook",
            "url": "https://www.justonecookbook.com/feed/",
            "category": "cooking"
        },
        {
            "name": "NYT Cooking",
            "url": "https://cooking.nytimes.com/sitemaps/new.xml",
            "category": "cooking"
        },
        {
            "name": "Resy Blog",
            "url": "https://blog.resy.com/feed/",
            "category": "cooking"
        },
        {
            "name": "My Greek Dish",
            "url": "https://www.mygreekdish.com/feed/",
            "category": "cooking"
        },
        {
            "name": "Grub Street",
            "url": "https://www.grubstreet.com/feeds/all.rss",
            "category": "cooking"
        },
        {
            "name": "Bon Appétit",
            "url": "https://www.bonappetit.com/feed/rss",
            "category": "cooking"
        },
        {
            "name": "The Infatuation",
            "url": "https://www.theinfatuation.com/feed",
            "category": "cooking"
        },
        {
            "name": "Taste Cooking",
            "url": "https://www.tastecooking.com/feed/",
            "category": "cooking"
        },
        {
            "name": "Food & Wine",
            "url": "https://www.foodandwine.com/rss/all.xml",
            "category": "cooking"
        },
        {
            "name": "Roads & Kingdoms",
            "url": "https://roadsandkingdoms.com/feed/",
            "category": "cooking"
        },
        # Podcasts
        {
            "name": "The Sporkful (Podcast)",
            "url": "https://feeds.megaphone.fm/sporkful",
            "category": "cooking"
        },
        {
            "name": "Gastropod (Podcast)",
            "url": "https://feeds.megaphone.fm/gastropod",
            "category": "cooking"
        },
        {
            "name": "The Recipe (Podcast)",
            "url": "https://feeds.megaphone.fm/ATKPOD2960883173",
            "category": "cooking"
        },
        {
            "name": "Radio Cherry Bombe (Podcast)",
            "url": "https://www.omnycontent.com/d/playlist/aaea4e69-af51-495e-afc9-a9760146922b/c9f63bd2-fc73-4b52-a1ac-ab8a00f8ab59/3bb59a7e-e56f-46e2-b3bf-ab8a00f8ab68/podcast.rss",
            "category": "cooking"
        },
    ],
}


def create_requests_session() -> requests.Session:
    """
    Create a requests session with retry logic and proper headers.

    Returns:
        Configured requests Session
    """
    session = requests.Session()

    # Configure retry strategy
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "OPTIONS"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    # Set proper headers
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/rss+xml, application/xml, text/xml, application/atom+xml, */*',
        'Accept-Language': 'en-US,en;q=0.9',
    })

    return session


def fetch_feed(feed_url: str, feed_name: str, days_back: int = 7) -> List[Dict[str, Any]]:
    """
    Fetch and parse an RSS feed.

    Args:
        feed_url: URL of the RSS feed
        feed_name: Name of the feed source
        days_back: Number of days to look back for content

    Returns:
        List of articles with relevant information
    """
    print(f"Fetching {feed_name}...")

    try:
        # Create session with retry logic
        session = create_requests_session()

        # Fetch the feed content with timeout
        response = session.get(feed_url, timeout=10)
        response.raise_for_status()

        # Parse the feed content
        feed = feedparser.parse(response.content)

        if feed.bozo:
            print(f"  ⚠️  Warning: Feed may have parsing issues: {feed.bozo_exception}")

        if not feed.entries:
            print(f"  ⚠️  No entries found in feed")

        # Calculate cutoff date
        cutoff_date = datetime.now() - timedelta(days=days_back)

        articles = []
        for entry in feed.entries:
            # Parse publication date
            pub_date = None
            try:
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                    pub_date = datetime(*entry.updated_parsed[:6])
            except (TypeError, ValueError) as e:
                # If date parsing fails, include the article anyway
                pass

            # Skip if too old (but include if date unknown)
            if pub_date and pub_date < cutoff_date:
                continue

            # Extract content
            summary = ""
            if hasattr(entry, 'summary'):
                summary = entry.summary
            elif hasattr(entry, 'description'):
                summary = entry.description

            article = {
                "title": entry.get('title', 'No Title'),
                "link": entry.get('link', ''),
                "published": pub_date.isoformat() if pub_date else None,
                "summary": summary,
                "source": feed_name,
            }

            articles.append(article)

        print(f"  ✓ Found {len(articles)} recent articles")
        return articles

    except requests.exceptions.Timeout:
        print(f"  ✗ Timeout fetching {feed_name} (took >10s)")
        return []
    except requests.exceptions.ConnectionError as e:
        print(f"  ✗ Connection error for {feed_name}: {str(e)}")
        return []
    except requests.exceptions.HTTPError as e:
        print(f"  ✗ HTTP error for {feed_name}: {e.response.status_code}")
        return []
    except Exception as e:
        print(f"  ✗ Error fetching {feed_name}: {type(e).__name__}: {str(e)}")
        return []


def get_source_prioritization() -> Dict[str, float]:
    """
    Get source scores from database for prioritization.

    Returns:
        Dictionary mapping source names to scores (0.0-1.0)
    """
    try:
        db = DigestDatabase()
        if db.connect():
            scores_list = db.get_source_scores()
            db.close()

            # Convert to dict and add default score for new sources
            scores = {item['source_name']: item['score'] for item in scores_list}
            return scores
    except Exception as e:
        print(f"⚠️  Could not load source scores: {str(e)}")

    return {}


def prioritize_sources(sources: List[Dict[str, Any]], scores: Dict[str, float]) -> List[Dict[str, Any]]:
    """
    Sort sources by their feedback scores (highest first).
    Sources without scores get a neutral 0.5 score.

    Args:
        sources: List of source dictionaries
        scores: Dictionary mapping source names to scores

    Returns:
        Sorted list of sources
    """
    def get_score(source):
        return scores.get(source['name'], 0.5)  # Default to neutral score

    return sorted(sources, key=get_score, reverse=True)


def fetch_all_feeds(days_back: int = 7, use_prioritization: bool = True) -> Dict[str, List[Dict[str, Any]]]:
    """
    Fetch all RSS feeds organized by category.
    Optionally prioritizes sources based on user feedback.

    Args:
        days_back: Number of days to look back for content
        use_prioritization: Whether to prioritize sources by feedback scores

    Returns:
        Dictionary with categories as keys and lists of articles as values
    """
    print("\n🔍 Fetching RSS Feeds...\n")

    # Get source scores for prioritization
    scores = {}
    if use_prioritization:
        print("📊 Loading source scores for prioritization...")
        scores = get_source_prioritization()
        if scores:
            print(f"   Found scores for {len(scores)} sources")
        print()

    all_content = {}

    for category, sources in RSS_SOURCES.items():
        print(f"\n📂 {category.upper().replace('_', ' ')}")

        # Prioritize sources if enabled
        if use_prioritization and scores:
            sources = prioritize_sources(sources, scores)
            print("   ⭐ Sources ordered by feedback scores")

        category_articles = []

        for source in sources:
            # Show score if available
            score_info = ""
            if source['name'] in scores:
                score_info = f" [Score: {scores[source['name']]:.2f}]"

            articles = fetch_feed(source["url"], source["name"], days_back)

            # Add category to each article
            for article in articles:
                article["category"] = source["category"]

            category_articles.extend(articles)

            # Be polite with rate limiting
            time.sleep(1)

        all_content[category] = category_articles
        print(f"  Total: {len(category_articles)} articles")

    return all_content


def save_content(content: Dict[str, List[Dict[str, Any]]], output_dir: str = "data/raw_content"):
    """
    Save fetched content to JSON file.

    Args:
        content: Dictionary of categorized articles
        output_dir: Directory to save the content
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_path / f"rss_content_{timestamp}.json"

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(content, f, indent=2, ensure_ascii=False)

    print(f"\n💾 Content saved to: {filename}")
    return filename


if __name__ == "__main__":
    # Fetch content from the last 3 days for daily digest
    content = fetch_all_feeds(days_back=3)

    # Save to file
    save_content(content)

    # Print summary
    total_articles = sum(len(articles) for articles in content.values())
    print(f"\n✨ Total articles fetched: {total_articles}")
