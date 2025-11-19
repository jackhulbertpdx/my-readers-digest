"""
Digest Generator
Generates HTML digest from curated snippets and stores in database.
"""

from jinja2 import Template, Environment, FileSystemLoader
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import json
import os
import uuid
from dotenv import load_dotenv
from database import DigestDatabase

load_dotenv()


def load_template(template_path: str = "templates/digest_template.html") -> Template:
    """
    Load the HTML template.

    Args:
        template_path: Path to the template file

    Returns:
        Jinja2 Template object
    """
    template_dir = Path(template_path).parent
    template_name = Path(template_path).name

    env = Environment(loader=FileSystemLoader(template_dir))
    return env.get_template(template_name)


def generate_digest(
    snippets_data: Dict[str, Any],
    output_dir: str = "output",
    store_in_db: bool = True
) -> Path:
    """
    Generate HTML digest from snippets data.

    Args:
        snippets_data: Dictionary containing digest data with categories and snippets
        output_dir: Directory to save the generated digest
        store_in_db: Whether to store the newsletter in the database

    Returns:
        Path to the generated HTML file
    """
    print("\n📝 Generating digest...\n")

    # Generate newsletter ID if not provided
    if 'newsletter_id' not in snippets_data:
        snippets_data['newsletter_id'] = f"newsletter_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # Add unique IDs to snippets if not present
    for category in snippets_data.get('categories', []):
        for i, snippet in enumerate(category.get('snippets', [])):
            if 'id' not in snippet:
                snippet['id'] = f"{snippets_data['newsletter_id']}_snippet_{i+1}"

    # Load template
    template = load_template()

    # Prepare data for template
    digest_date = snippets_data.get('date', datetime.now().strftime("%A, %B %d, %Y"))
    feedback_api_url = os.getenv('FEEDBACK_API_URL', 'http://localhost:5000')

    # Render template
    html_content = template.render(
        date=digest_date,
        newsletter_id=snippets_data['newsletter_id'],
        categories=snippets_data['categories'],
        feedback_api_url=feedback_api_url
    )

    # Save to file
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d")
    filename = output_path / f"digest_{timestamp}.html"

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"✓ Digest generated: {filename}")

    # Store in database
    if store_in_db:
        print("\n💾 Storing in database...")
        db = DigestDatabase()
        if db.connect():
            db.initialize_schema()

            # Extract topics for database storage
            topics = []
            for category in snippets_data.get('categories', []):
                for snippet in category.get('snippets', []):
                    topics.append({
                        'snippet_id': snippet.get('id'),
                        'category': category.get('title'),
                        'title': snippet.get('title'),
                        'source_name': snippet.get('source_name'),
                        'source_url': snippet.get('source_url')
                    })

            db.store_newsletter(
                newsletter_id=snippets_data['newsletter_id'],
                title=snippets_data.get('title', f"Jack of All Trades - {digest_date}"),
                topics=topics
            )

            db.close()
            print("✓ Stored in database")

    return filename


def create_sample_digest():
    """
    Create a sample digest for testing.
    """
    sample_data = {
        "title": "Jack of All Trades - Sample Digest",
        "date": "Monday, November 18, 2024",
        "categories": [
            {
                "title": "Visual Arts & Interiors",
                "snippets": [
                    {
                        "title": "Why Museums Are Ditching White Walls",
                        "story": "Turns out the ubiquitous white gallery wall wasn't always the norm - it only became standard in the 1960s. Now, museums are rediscovering colored walls because they've found that art actually looks better (and sells for more) against darker backgrounds. The Louvre's recent renovation added deep blues and greens, and visitors are spending 40% more time in those galleries.",
                        "why_it_matters": "It's a reminder that even the most 'neutral' design choices are cultural decisions, not universal truths.",
                        "conversation_starter": "I read this wild thing about how museums are getting rid of white walls because art actually looks better on color - who knew?",
                        "source_name": "99% Invisible",
                        "source_url": "https://99percentinvisible.org"
                    },
                    {
                        "title": "The Secret Life of Street Furniture",
                        "story": "Those metal rings you see embedded in sidewalks all over old cities? They're not just random - they're 'hitching rings' from when horses were the primary mode of transportation. Cities are starting to catalog and preserve them as historical artifacts, with some dating back to the 1700s. Portland alone has over 5,000 still in place.",
                        "why_it_matters": "It's a tangible reminder that our entire urban infrastructure was designed for a completely different world.",
                        "conversation_starter": "You know those metal rings in old sidewalks? I just learned they're from when people tied up horses like we park cars today.",
                        "source_name": "The Pudding",
                        "source_url": "https://pudding.cool"
                    }
                ]
            },
            {
                "title": "Technology",
                "snippets": [
                    {
                        "title": "Why AirTags Are Becoming Murder Evidence",
                        "story": "AirTags are showing up in an unexpected place: murder trials. Prosecutors are using AirTag location data to place suspects at crime scenes, and defense attorneys are using them to create alibis. The technology is so precise that it's replacing cell phone tower data in many cases, and raising new questions about privacy and surveillance.",
                        "why_it_matters": "It's a stark reminder that 'find my keys' technology is also 'track any person' technology.",
                        "conversation_starter": "Did you see that AirTags are now being used as evidence in murder trials? The same thing we use to find our keys.",
                        "source_name": "Hard Fork (NYT)",
                        "source_url": "https://nytimes.com/hardfork"
                    },
                    {
                        "title": "The AI That Only Works On Tuesdays",
                        "story": "Researchers discovered that some AI models perform noticeably worse on Mondays and Fridays - not because of the AI itself, but because the training data reflected human work patterns. The models learned that content created on Mondays tends to be lower quality (people are groggy) and Fridays are rushed (people are checking out). So now AI is mimicking our bad work habits.",
                        "why_it_matters": "It reveals how AI doesn't just learn our knowledge - it learns our biases, laziness, and cultural patterns too.",
                        "conversation_starter": "Apparently AI works worse on Mondays because it learned from humans who also suck on Mondays.",
                        "source_name": "Import AI",
                        "source_url": "https://importai.com"
                    }
                ]
            },
            {
                "title": "Music",
                "snippets": [
                    {
                        "title": "The Vinyl Shortage Is Getting Weird",
                        "story": "There's such a backlog at vinyl pressing plants that some artists are releasing digital albums a full year before the vinyl version comes out. The weird part? Fans are buying both, treating vinyl as a 'deluxe later edition' rather than the primary release. It's completely reversed the traditional music release strategy.",
                        "why_it_matters": "Shows how physical media has become a collectible luxury rather than the default format.",
                        "conversation_starter": "It's wild that some bands are now releasing albums digitally first and then vinyl comes out a year later because the plants are so backed up.",
                        "source_name": "Pitchfork",
                        "source_url": "https://pitchfork.com"
                    }
                ]
            }
        ]
    }

    return generate_digest(sample_data)


if __name__ == "__main__":
    # Generate sample digest
    output_file = create_sample_digest()

    print(f"\n✨ Sample digest created!")
    print(f"📂 Open in browser: file://{output_file.absolute()}")
    print(f"\n💡 To test feedback:")
    print(f"   1. Start the API server: python src/feedback_api.py")
    print(f"   2. Open the digest in your browser")
    print(f"   3. Click the 👍/👎 buttons")
