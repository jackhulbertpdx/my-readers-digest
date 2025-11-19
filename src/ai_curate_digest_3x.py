"""
AI-Powered 3x Daily Digest Curation
Morning, Afternoon, and Evening editions with time-appropriate energy.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple
from dotenv import load_dotenv
from generate_digest import generate_digest
from database import DigestDatabase

load_dotenv()

ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')


def get_time_of_day() -> Tuple[str, str, str]:
    """
    Determine time of day and return (period, energy, focus).

    Returns:
        Tuple of (period, energy_description, content_focus)
    """
    # Get current hour in CST (UTC-6)
    from datetime import timezone, timedelta
    cst = timezone(timedelta(hours=-6))
    now = datetime.now(cst)
    hour = now.hour

    if 4 <= hour < 11:
        return (
            "morning",
            "energizing, action-oriented, forward-looking",
            "Technology news, new projects, local activism, breaking developments. Make it feel like the start of something."
        )
    elif 11 <= hour < 17:
        return (
            "afternoon",
            "intellectual, analytical, thought-provoking",
            "Design deep-dives, architecture analysis, data visualizations, political commentary. Make it feel like a mental workout."
        )
    else:
        return (
            "evening",
            "reflective, cultural, entertaining",
            "Music discoveries, restaurant culture, socialist thought, cooking inspiration. Make it feel like unwinding with something interesting."
        )


def generate_creative_title(snippets: List[Dict], period: str) -> str:
    """
    Use Claude to generate a creative, headline-style title.

    Args:
        snippets: List of all curated snippets
        period: Time of day (morning/afternoon/evening)

    Returns:
        Creative title string
    """
    if not ANTHROPIC_API_KEY:
        return f"The {period.title()} Brief"

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        # Summarize the snippets
        snippet_summaries = "\n".join([
            f"- {s.get('title', 'Untitled')}: {s.get('story', '')[:150]}"
            for s in snippets[:4]  # Use top 4 snippets
        ])

        period_styles = {
            "morning": "energizing and action-oriented, like 'Today's Power Moves' or 'What's Breaking Now'",
            "afternoon": "intellectual and intriguing, like 'The Midday Deep Dive' or 'Food for Thought'",
            "evening": "relaxed and cultural, like 'Tonight's Wind-Down' or 'The Evening Brief'"
        }

        prompt = f"""Generate a creative, headline-style title for a {period} digest newsletter.

The digest contains these stories:
{snippet_summaries}

Requirements:
- 3-6 words maximum
- Style should be {period_styles.get(period, 'engaging')}
- Capture the essence or theme of the content
- Make it feel personal and direct
- NO colons, NO "Edition", NO dates
- Examples of good styles: "When Algorithms Fail", "The Vinyl Rebellion", "Democracy's New Language"

Return ONLY the title, nothing else."""

        message = client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=50,
            messages=[{"role": "user", "content": prompt}]
        )

        title = message.content[0].text.strip().strip('"').strip("'")
        return title

    except Exception as e:
        print(f"  ⚠️  Title generation failed: {e}")
        return f"The {period.title()} Brief"


def load_claude_instructions() -> str:
    """Load curation instructions from CLAUDE.md"""
    claude_md_path = Path("claude.md")
    if claude_md_path.exists():
        with open(claude_md_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ""


def load_latest_rss_content() -> Dict[str, List[Dict]]:
    """Load the most recent RSS content JSON file."""
    content_dir = Path("data/raw_content")
    if not content_dir.exists():
        return {}

    json_files = list(content_dir.glob("rss_content_*.json"))
    if not json_files:
        return {}

    latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
    print(f"✓ Loading RSS content from: {latest_file.name}")

    with open(latest_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_latest_podcast_transcripts() -> Dict[str, List[Dict]]:
    """Load the most recent podcast transcript JSON file."""
    content_dir = Path("data/raw_content")
    if not content_dir.exists():
        return {}

    json_files = list(content_dir.glob("podcast_transcripts_*.json"))
    if not json_files:
        print("  ℹ️  No podcast transcripts found")
        return {}

    latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
    print(f"✓ Loading podcast transcripts from: {latest_file.name}")

    with open(latest_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def convert_transcripts_to_articles(transcripts: Dict[str, List[Dict]]) -> Dict[str, List[Dict]]:
    """
    Convert podcast transcript format to article format for consistent curation.

    Args:
        transcripts: Dictionary of categorized transcripts

    Returns:
        Dictionary in same format as RSS content
    """
    converted = {}

    for category, transcript_list in transcripts.items():
        articles = []

        for transcript in transcript_list:
            # Extract first ~1000 characters as summary
            full_text = transcript.get('transcript', '')
            summary = full_text[:1000] + "..." if len(full_text) > 1000 else full_text

            article = {
                "title": f"{transcript.get('podcast_name', 'Podcast')} - {transcript.get('title', 'Episode')}",
                "link": transcript.get('video_url', ''),
                "published": transcript.get('fetched_at'),
                "summary": summary,
                "source": f"{transcript.get('podcast_name', 'Unknown')} (Podcast)",
                "category": category,
                "type": "podcast",  # Mark as podcast for identification
                "duration_minutes": transcript.get('duration_minutes', 0)
            }

            articles.append(article)

        if articles:
            converted[category] = articles

    return converted


def merge_content_sources(rss_content: Dict[str, List[Dict]], podcast_content: Dict[str, List[Dict]]) -> Dict[str, List[Dict]]:
    """
    Merge RSS articles and podcast transcripts into a single content dictionary.

    Args:
        rss_content: Dictionary of RSS articles by category
        podcast_content: Dictionary of podcast transcripts by category

    Returns:
        Merged dictionary with both sources
    """
    merged = {}

    # Get all categories
    all_categories = set(list(rss_content.keys()) + list(podcast_content.keys()))

    for category in all_categories:
        rss_articles = rss_content.get(category, [])
        podcast_articles = podcast_content.get(category, [])

        # Combine both sources
        merged[category] = rss_articles + podcast_articles

    return merged


def curate_with_claude(
    content: Dict[str, List[Dict]],
    instructions: str,
    period: str,
    energy: str,
    focus: str
) -> List[Dict]:
    """
    Use Claude to curate content for specific time of day.

    Args:
        content: Raw RSS content by category
        instructions: Base instructions from CLAUDE.md
        period: Time of day (morning/afternoon/evening)
        energy: Energy description for this time
        focus: Content focus for this time

    Returns:
        List of curated categories with snippets
    """
    try:
        import anthropic
    except ImportError:
        print("❌ Anthropic library not installed")
        return []

    if not ANTHROPIC_API_KEY:
        print("❌ ANTHROPIC_API_KEY not set")
        return []

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    # Category mapping
    category_names = {
        'visual_arts': 'Visual Arts & Interiors',
        'technology': 'Technology',
        'local_politics': 'Local Politics & Activism',
        'socialism': 'Socialist Thought & Economics',
        'music': 'Music & Sound',
        'cooking': 'Cooking & Restaurants'
    }

    # Time-based category priorities
    category_priorities = {
        'morning': ['technology', 'local_politics', 'visual_arts'],
        'afternoon': ['visual_arts', 'technology', 'socialism'],
        'evening': ['music', 'cooking', 'socialism']
    }

    priority_categories = category_priorities.get(period, list(category_names.keys()))

    curated_categories = []
    total_snippets = 0
    max_snippets = 6  # Limit to 6 snippets per edition

    # Prioritize categories based on time of day
    sorted_categories = sorted(
        content.items(),
        key=lambda x: priority_categories.index(x[0]) if x[0] in priority_categories else 999
    )

    for category_key, articles in sorted_categories:
        if not articles or total_snippets >= max_snippets:
            continue

        category_title = category_names.get(category_key, category_key.replace('_', ' ').title())
        snippets_needed = min(2, max_snippets - total_snippets)

        print(f"\n🤖 Curating {category_title} ({period} edition)...")

        articles_text = "\n\n".join([
            f"**Article {i+1}:**\n"
            f"Title: {article.get('title', 'Untitled')}\n"
            f"Source: {article.get('source', 'Unknown')}\n"
            f"URL: {article.get('link', '')}\n"
            f"Summary: {article.get('summary', 'No summary')[:1000]}"
            for i, article in enumerate(articles[:20])  # Increased from 10 to 20 for more variety
        ])

        # Get recently used sources to avoid duplication
        db = DigestDatabase()
        recently_used_sources = []
        if db.connect():
            try:
                # Get sources from last 3 digests
                recent_newsletters = db.get_recent_newsletters(limit=3)
                for newsletter in recent_newsletters:
                    topics = newsletter.get('topics', [])
                    if isinstance(topics, str):
                        import json
                        topics = json.loads(topics)
                    for topic in topics:
                        recently_used_sources.append(topic.get('source_name', ''))
            except:
                pass
            db.close()

        # Remove duplicates
        recently_used_sources = list(set(recently_used_sources))
        diversity_instruction = ""
        if recently_used_sources:
            diversity_instruction = f"\n\nIMPORTANT - SOURCE DIVERSITY:\nThese sources were used in recent digests: {', '.join(recently_used_sources[:10])}\nPRIORITIZE different sources to maximize diversity. Only use recently-used sources if they have exceptional content."

        prompt = f"""You are curating a {period.upper()} digest for someone who wants to be interesting and conversation-ready.

TIME OF DAY: {period}
ENERGY: {energy}
CONTENT FOCUS: {focus}

{instructions[:2000]}

Here are articles from "{category_title}". Curate the {snippets_needed} BEST articles that fit the {period} vibe.

ARTICLES:
{articles_text}

Return valid JSON:
{{
  "snippets": [
    {{
      "title": "Compelling 3-7 word title",
      "story": "3-4 sentences, conversational, with specific names/numbers/quotes",
      "why_you_care": "2-3 sentences in second person (you/your) explaining why THIS matters. Match the {period} energy: {energy}",
      "key_quote": "Most memorable phrase or stat",
      "conversation_starter": "First person, natural dialogue you'd actually say",
      "source_name": "Source name",
      "source_url": "URL",
      "author": "Author or null"
    }}
  ]
}}

CRITICAL for {period} edition:
- Content should feel {energy}
- Focus on: {focus}
- Only include genuinely interesting articles
- "why_you_care" in SECOND PERSON (you/your)
- conversation_starter in FIRST PERSON
- MAXIMIZE SOURCE DIVERSITY - pick from different sources{diversity_instruction}
- Return ONLY valid JSON"""

        try:
            message = client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )

            response_text = message.content[0].text

            # Clean up response - handle markdown and explanatory text
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]

            # Find JSON object - look for first { and last }
            first_brace = response_text.find('{')
            last_brace = response_text.rfind('}')

            if first_brace != -1 and last_brace != -1:
                response_text = response_text[first_brace:last_brace + 1]

            response_json = json.loads(response_text.strip())
            snippets = response_json.get('snippets', [])

            if snippets:
                print(f"  ✓ Curated {len(snippets)} snippets")
                curated_categories.append({
                    'title': category_title,
                    'snippets': snippets
                })
                total_snippets += len(snippets)

        except json.JSONDecodeError as e:
            print(f"  ❌ JSON parse error: {e}")
            print(f"  Response: {response_text[:200]}")
        except Exception as e:
            print(f"  ❌ Error: {e}")

    return curated_categories


def create_3x_daily_digest():
    """Main function to create time-appropriate digest."""
    period, energy, focus = get_time_of_day()

    print(f"\n📰 Creating {period.upper()} Digest\n")
    print("=" * 60)
    print(f"⏰ Time: {period}")
    print(f"⚡ Energy: {energy}")
    print(f"🎯 Focus: {focus}")
    print("=" * 60)

    # Load instructions
    print("\n📖 Loading curation instructions...")
    instructions = load_claude_instructions()

    # Load RSS content
    print("\n📰 Loading content sources...")
    rss_content = load_latest_rss_content()
    podcast_transcripts = load_latest_podcast_transcripts()

    # Convert podcasts to article format
    if podcast_transcripts:
        podcast_articles = convert_transcripts_to_articles(podcast_transcripts)
        print(f"✓ Converted {sum(len(p) for p in podcast_articles.values())} podcast transcripts")
    else:
        podcast_articles = {}

    # Merge both sources
    content = merge_content_sources(rss_content, podcast_articles)

    if not content:
        print("❌ No content found")
        return None

    total_articles = sum(len(articles) for articles in content.values())
    total_rss = sum(len(articles) for articles in rss_content.values())
    total_podcasts = sum(len(articles) for articles in podcast_articles.values())

    print(f"✓ Found {total_articles} total items ({total_rss} RSS articles + {total_podcasts} podcast transcripts)")

    # Curate with time-aware AI
    print(f"\n🎨 Starting {period} AI curation...")
    curated_categories = curate_with_claude(content, instructions, period, energy, focus)

    if not curated_categories:
        print("❌ No content curated")
        return None

    # Collect all snippets for title generation
    all_snippets = []
    for cat in curated_categories:
        all_snippets.extend(cat['snippets'])

    # Generate creative title
    print("\n✨ Generating creative title...")
    creative_title = generate_creative_title(all_snippets, period)
    print(f"  ✓ Title: {creative_title}")

    # Build digest data
    digest_data = {
        'title': creative_title,
        'date': datetime.now().strftime("%A, %B %d, %Y - %I:%M %p"),
        'categories': curated_categories
    }

    # Generate HTML
    print("\n📝 Generating HTML digest...")
    output_file = generate_digest(digest_data, store_in_db=True)

    print(f"\n✨ {period.title()} digest created!")
    print(f"📂 {output_file}")
    print(f"📊 {len(curated_categories)} categories, {sum(len(c['snippets']) for c in curated_categories)} snippets")

    return output_file


if __name__ == "__main__":
    output_file = create_3x_daily_digest()

    if output_file:
        print(f"\n💡 To send: python src/send_email.py {output_file}")
