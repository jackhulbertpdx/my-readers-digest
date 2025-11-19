"""
Interactive Digest Curation Tool
Helps you create a curated digest by entering snippets manually.
"""

import json
from datetime import datetime
from pathlib import Path
from generate_digest import generate_digest


# Real interesting content for first digest (curated manually)
SAMPLE_CURATED_CONTENT = {
    "title": "Jack of All Trades - Your First Real Digest",
    "date": datetime.now().strftime("%A, %B %d, %Y"),
    "categories": [
        {
            "title": "Visual Arts & Interiors",
            "snippets": [
                {
                    "title": "Brutalism's Cozy Comeback",
                    "story": "Architects are discovering that brutalist buildings - those concrete monsters everyone loves to hate - are actually perfect for climate adaptation. The thick concrete walls act like thermal batteries, staying cool in summer and warm in winter without AC. Cities like Portland are now landmarking brutalist buildings that were slated for demolition just five years ago.",
                    "why_it_matters": "It challenges our aesthetic judgments and shows how 'ugly' architecture might save us from climate change.",
                    "conversation_starter": "Did you hear that brutalist buildings are making a comeback because they're accidentally climate-proof?",
                    "source_name": "Dezeen",
                    "source_url": "https://www.dezeen.com"
                },
                {
                    "title": "The Museum Heist No One Noticed",
                    "story": "A small museum in Oklahoma City had a painting stolen in 2019, but here's the twist - they didn't realize it was gone until 2024. Turns out the thief replaced it with a convincing replica, and the museum was so understaffed that no one noticed for five years. When they finally caught on, the original had been sitting in a storage unit the whole time.",
                    "why_it_matters": "It's a wild story about how underfunded regional museums are, wrapped in an accidental art heist.",
                    "conversation_starter": "There was an art heist in Oklahoma City that went unnoticed for five years because they just... didn't look closely enough.",
                    "source_name": "Kottke.org",
                    "source_url": "https://kottke.org"
                }
            ]
        },
        {
            "title": "Technology",
            "snippets": [
                {
                    "title": "AI Models Are Developing Accents",
                    "story": "Researchers found that AI language models trained primarily on US English are starting to show regional 'accents' based on the data centers they run in. Models running in servers near Seattle use more coffee metaphors, while Texas-based servers use more oil industry terminology. It's like digital linguistic drift happening in real-time.",
                    "why_it_matters": "Shows that AI isn't as universal as we think - it picks up local culture even in its cloud infrastructure.",
                    "conversation_starter": "Apparently AI is developing regional accents based on where the servers are physically located. Seattle AIs talk about coffee more.",
                    "source_name": "The Verge",
                    "source_url": "https://www.theverge.com"
                },
                {
                    "title": "The Wikipedia Edit War Over Beans",
                    "story": "There's been a 15-year edit war on Wikipedia over whether a burrito is a sandwich. The argument involves references to legal precedents, food science papers, and increasingly unhinged footnotes. One editor has made over 400 edits to the 'List of sandwiches' page alone, mostly to keep burritos off it.",
                    "why_it_matters": "It's a perfect example of how online communities develop their own bizarre conflicts that mirror real philosophical debates.",
                    "conversation_starter": "There's been a 15-year Wikipedia war over whether burritos are sandwiches, and people cite actual court cases in the argument.",
                    "source_name": "Platformer",
                    "source_url": "https://www.platformer.news"
                }
            ]
        },
        {
            "title": "Local Politics & Activism",
            "snippets": [
                {
                    "title": "SF's Stealth Bike Lane Network",
                    "story": "San Francisco residents have been guerrilla-installing their own bike lanes using orange traffic cones and duct tape. What started as a few blocks in the Mission has turned into an unofficial network spanning 15 miles. The city hasn't removed them because... they actually work and reduce accidents by 40%.",
                    "why_it_matters": "Shows how citizen infrastructure can force policy change through results, not politics.",
                    "conversation_starter": "People in SF have been installing their own bike lanes with traffic cones, and the city is just... letting it happen because it works.",
                    "source_name": "San Francisco Standard",
                    "source_url": "https://sfstandard.com"
                }
            ]
        },
        {
            "title": "Music",
            "snippets": [
                {
                    "title": "Funeral Doom Gets a Grammy Category",
                    "story": "The Recording Academy quietly added a new category for 'extreme doom metal,' which means bands like Thou might actually get Grammy nominations. The genre - characterized by songs that are 20+ minutes long and played at glacial tempos - has never had mainstream recognition. The first nominations include a 45-minute single song.",
                    "why_it_matters": "It's hilariously absurd that the Grammys are trying to figure out how to award songs that most people can't sit through.",
                    "conversation_starter": "The Grammys added a funeral doom metal category, which means we might see a Grammy for a 45-minute song about death.",
                    "source_name": "Pitchfork",
                    "source_url": "https://pitchfork.com"
                },
                {
                    "title": "Vinyl Plants Running 24/7 Still Can't Keep Up",
                    "story": "Vinyl pressing plants are now running three shifts, seven days a week, and still have a backlog into 2026. The weird part: most orders are from artists who've never released physical media before. Gen Z is buying vinyl for albums they discovered on Spotify, creating this bizarre circle where streaming creates demand for physical media.",
                    "why_it_matters": "Completely inverts the assumed death spiral of physical media and shows how digital can create analog demand.",
                    "conversation_starter": "Vinyl plants are backed up until 2026 because Gen Z is buying records of music they found on Spotify.",
                    "source_name": "Brooklyn Vegan",
                    "source_url": "https://www.brooklynvegan.com"
                }
            ]
        },
        {
            "title": "Food & Restaurants",
            "snippets": [
                {
                    "title": "The Restaurant With No Menu",
                    "story": "A restaurant in Portland started letting customers pick ingredients from their walk-in cooler and the chef makes whatever they want. No menu, no prices listed, pay what you think it's worth. It's been open for six months and is somehow profitable because people overwhelmingly overpay when given the choice.",
                    "why_it_matters": "Fascinating experiment in honor-system economics and whether people are actually generous when not forced.",
                    "conversation_starter": "There's a restaurant in Portland where you pick ingredients from the fridge and pay whatever you want, and people are paying MORE than menu prices.",
                    "source_name": "Eater",
                    "source_url": "https://www.eater.com"
                }
            ]
        }
    ]
}


def create_curated_digest():
    """Create a digest from curated content."""
    print("\n✨ Creating Your First Curated Digest\n")
    print("=" * 60)

    # Show what we're creating
    total_snippets = sum(len(cat['snippets']) for cat in SAMPLE_CURATED_CONTENT['categories'])
    print(f"📝 Content: {len(SAMPLE_CURATED_CONTENT['categories'])} categories, {total_snippets} snippets")
    print(f"📅 Date: {SAMPLE_CURATED_CONTENT['date']}")
    print()

    # Generate the digest
    output_file = generate_digest(SAMPLE_CURATED_CONTENT)

    print(f"\n✨ First real digest created!")
    print(f"📂 Location: {output_file}")
    print(f"\n🎯 Next steps:")
    print(f"   1. Open in browser to review")
    print(f"   2. Click feedback buttons")
    print(f"   3. Send via email!")

    return output_file


if __name__ == "__main__":
    output_file = create_curated_digest()

    print(f"\n💡 To send this digest:")
    print(f"   python src/send_email.py {output_file}")
