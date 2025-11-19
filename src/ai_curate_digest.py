"""
AI-Powered Digest Curation
Uses Claude to curate high-quality snippets from RSS content per CLAUDE.md spec.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from dotenv import load_dotenv
from generate_digest import generate_digest
from database import DigestDatabase

load_dotenv()

# Get Claude API key from environment
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')

if not ANTHROPIC_API_KEY:
    print("⚠️  Warning: ANTHROPIC_API_KEY not set. Install with:")
    print("   pip install anthropic")
    print("   export ANTHROPIC_API_KEY=your_key")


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
    print(f"✓ Loading content from: {latest_file.name}")

    with open(latest_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def curate_with_claude(content: Dict[str, List[Dict]], instructions: str) -> List[Dict]:
    """
    Use Claude to curate content into high-quality snippets.

    Args:
        content: Raw RSS content by category
        instructions: Curation instructions from CLAUDE.md

    Returns:
        List of curated categories with snippets
    """
    try:
        import anthropic
    except ImportError:
        print("❌ Anthropic library not installed. Install with: pip install anthropic")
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

    curated_categories = []

    for category_key, articles in content.items():
        if not articles or len(articles) == 0:
            continue

        category_title = category_names.get(category_key, category_key.replace('_', ' ').title())

        print(f"\n🤖 Curating {category_title}...")

        # Prepare article summaries for Claude
        articles_text = "\n\n".join([
            f"**Article {i+1}:**\n"
            f"Title: {article.get('title', 'Untitled')}\n"
            f"Source: {article.get('source', 'Unknown')}\n"
            f"URL: {article.get('link', '')}\n"
            f"Summary: {article.get('summary', 'No summary')[:1000]}\n"
            f"Published: {article.get('published', 'Unknown date')}"
            for i, article in enumerate(articles[:10])  # Send top 10 articles
        ])

        # Create prompt for Claude
        prompt = f"""You are curating a weekly digest for someone who wants to be interesting and conversation-ready.

{instructions[:3000]}

Here are articles from the "{category_title}" category. Please curate the 2 BEST articles into compelling snippets.

ARTICLES:
{articles_text}

Return your response as valid JSON with this structure:
{{
  "snippets": [
    {{
      "title": "Compelling 3-7 word title",
      "story": "3-4 sentences, written conversationally with specific names, numbers, quotes",
      "why_you_care": "2-3 sentences explaining specifically why THIS matters to YOU. Write in second person (you/your), not third person. Reference your specific interests: design, technology, local politics, socialism, experimental music, and cooking.",
      "key_quote": "Most memorable phrase or stat from the source",
      "conversation_starter": "Natural dialogue you would actually say - first person, casual tone",
      "source_name": "Source name from article",
      "source_url": "URL from article",
      "author": "Author if mentioned, or null"
    }}
  ]
}}

CRITICAL RULES:
- Only curate if articles are genuinely interesting and meet quality bar
- If no articles are good enough, return empty snippets array
- Must include specific names, numbers, quotes
- "why_you_care" must be PERSONAL and written in SECOND PERSON (you/your)
- conversation_starter must be FIRST PERSON and sound NATURAL
- NO generic phrases like "Fresh content from"
- Return ONLY valid JSON, no markdown formatting"""

        try:
            # Call Claude API
            message = client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=2048,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            response_text = message.content[0].text

            # Parse JSON response
            try:
                response_json = json.loads(response_text)
                snippets = response_json.get('snippets', [])

                if snippets:
                    print(f"  ✓ Curated {len(snippets)} snippets")
                    curated_categories.append({
                        'title': category_title,
                        'snippets': snippets
                    })
                else:
                    print(f"  ⚠️  No quality content found for this category")

            except json.JSONDecodeError as e:
                print(f"  ❌ Failed to parse Claude response: {e}")
                print(f"  Response: {response_text[:200]}")

        except Exception as e:
            print(f"  ❌ Error calling Claude API: {e}")

    return curated_categories


def create_ai_curated_digest():
    """Main function to create AI-curated digest."""
    print("\n🤖 Creating AI-Curated Digest\n")
    print("=" * 60)

    # Load instructions
    print("📖 Loading curation instructions from CLAUDE.md...")
    instructions = load_claude_instructions()
    if not instructions:
        print("⚠️  CLAUDE.md not found, using minimal instructions")

    # Load RSS content
    print("\n📰 Loading RSS content...")
    content = load_latest_rss_content()

    if not content:
        print("❌ No RSS content found")
        return None

    total_articles = sum(len(articles) for articles in content.values())
    print(f"✓ Found {total_articles} articles across {len(content)} categories")

    # Curate with Claude
    print("\n🎨 Starting AI curation...")
    curated_categories = curate_with_claude(content, instructions)

    if not curated_categories:
        print("❌ No content was curated")
        return None

    # Generate digest
    digest_data = {
        'title': f"Jack of All Trades - {datetime.now().strftime('%B %d, %Y')}",
        'date': datetime.now().strftime("%A, %B %d, %Y"),
        'categories': curated_categories
    }

    print("\n📝 Generating HTML digest...")
    output_file = generate_digest(digest_data, store_in_db=True)

    print(f"\n✨ AI-curated digest created!")
    print(f"📂 {output_file}")
    print(f"📊 {len(curated_categories)} categories, {sum(len(c['snippets']) for c in curated_categories)} snippets")

    return output_file


if __name__ == "__main__":
    output_file = create_ai_curated_digest()

    if output_file:
        print(f"\n💡 To send this digest:")
        print(f"   python src/send_email.py {output_file}")
