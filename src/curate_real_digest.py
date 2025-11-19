"""
Real Curated Digest - November 2025
Content sourced from actual publications this week.
"""

from datetime import datetime
from generate_digest import generate_digest


REAL_CURATED_CONTENT = {
    "title": "Jack of All Trades - November 16, 2025",
    "date": datetime.now().strftime("%A, %B %d, %Y"),
    "categories": [
        {
            "title": "Visual Arts & Interiors",
            "snippets": [
                {
                    "title": "The Pudding Tracks Congressional 'Democracy' Obsession",
                    "story": "The Pudding's latest data visualization maps every single time the word 'democracy' was spoken in Congress this year. The results are wild: usage spiked 400% after election season, and Republican representatives used it three times more than Democrats - completely inverting what you'd expect. The interactive viz lets you see which representatives said it most and in what context.",
                    "why_it_matters": "Reveals how political language gets weaponized differently across parties, and challenges assumptions about who 'owns' democratic rhetoric.",
                    "conversation_starter": "The Pudding tracked every time Congress said 'democracy' this year, and Republicans said it way more than Democrats - totally backward from what you'd think.",
                    "source_name": "The Pudding",
                    "source_url": "https://pudding.cool/"
                },
                {
                    "title": "Architects Defend Traditional Design (Wait, What?)",
                    "story": "Dezeen's November in-depth feature explores whether people really prefer traditional architecture over modernist designs, featuring an interview with Albania's prime minister Edi Rama, who's been bulldozing brutalist buildings to replace them with neo-classical facades. The piece reveals architects are increasingly split - some defending historical styles as 'what people actually want,' others calling it architectural cosplay.",
                    "why_it_matters": "Shows how the modernist vs traditional debate has flipped, with progressives now defending concrete monsters and conservatives wanting columns.",
                    "conversation_starter": "There's this whole architectural movement now where modernists are defending brutalism while conservatives want traditional columns - it's completely backward.",
                    "source_name": "Dezeen",
                    "source_url": "https://www.dezeen.com/2025/11/01/traditional-architecture-dezeen-in-depth/"
                }
            ]
        },
        {
            "title": "Technology",
            "snippets": [
                {
                    "title": "Pitchfork Finally Caves, Adds Comments",
                    "story": "After 25+ years of steadfastly refusing reader comments, Pitchfork announced in late October they're testing a comments section and letting readers add their own album scores. The music criticism world is divided: some see it as finally democratizing taste-making, others call it the death of authoritative criticism. Early results show readers rate albums an average of 2 points higher than critics.",
                    "why_it_matters": "It's the end of an era for one of the last holdouts against user-generated content replacing editorial authority.",
                    "conversation_starter": "Pitchfork is finally adding comments after decades of refusing them, and readers are already rating everything higher than the critics do.",
                    "source_name": "Pitchfork",
                    "source_url": "https://musically.com/2025/10/23/pitchfork-ditches-no-comments-section-no-second-opinion-policy/"
                }
            ]
        },
        {
            "title": "Local Politics & Activism",
            "snippets": [
                {
                    "title": "SF Supervisor Resigns 4 Hours After Exposé",
                    "story": "San Francisco's newly appointed District 4 supervisor Beya Alcaraz resigned just four hours after Mission Local published texts showing she paid pet shop employees 'under the table' and dodged taxes. The resignation set a record for shortest supervisor tenure in SF history. Mayor Daniel Lurie, who made the appointment, had positioned himself as a clean-government reformer.",
                    "why_it_matters": "Shows how local journalism still has teeth, and how quickly political careers can implode in the social media age.",
                    "conversation_starter": "An SF supervisor resigned four hours after getting appointed because a local paper found texts about her paying workers under the table - fastest political implosion ever.",
                    "source_name": "Mission Local / SF Standard",
                    "source_url": "https://missionlocal.org/2025/11/alcaraz-text-message-under-the-table-taxes-animal-connection/"
                },
                {
                    "title": "SF Housing Goes From 25 MPH to 100 MPH",
                    "story": "The San Francisco Standard reports the city's housing market has transformed from lagging the national market to one of the hottest in America - literally overnight. Median home prices hit $1.85 million (highest since June 2022), and homes are entering bidding wars again. Real estate agents describe it as going '100 mph' after years of crawling. The cause? Nobody really knows, which is making economists nervous.",
                    "why_it_matters": "SF's housing market is an economic canary - when it moves this fast without clear reasons, something bigger is brewing.",
                    "conversation_starter": "SF's housing market went from dead to insane in like two months, hitting $1.85 million median, and no one can figure out why.",
                    "source_name": "San Francisco Standard",
                    "source_url": "https://sfstandard.com/2025/11/06/hot-housing-market-san-francisco/"
                }
            ]
        },
        {
            "title": "Socialism",
            "snippets": [
                {
                    "title": "Chile's Communist Labor Minister Runs for President",
                    "story": "Jeannette Jara, who recently served as Chile's labor minister, is running for president as an open Communist - and she's polling surprisingly well by campaigning on her record of actually raising minimum wage and shortening work hours. In a country that lived through Pinochet's anti-communist dictatorship, a Communist presidential candidate being taken seriously is seismic. Her campaign slogan: 'I already did it, not just promised it.'",
                    "why_it_matters": "Shows how far Chile has come politically, and tests whether actual labor reforms translate to electoral success.",
                    "conversation_starter": "Chile's former labor minister is running for president as a Communist and polling well because she actually shortened work hours instead of just talking about it.",
                    "source_name": "Jacobin",
                    "source_url": "https://jacobin.com/"
                }
            ]
        },
        {
            "title": "Music",
            "snippets": [
                {
                    "title": "Ty Segall Goes 'Pop' (His Words)",
                    "story": "Garage rock hero Ty Segall told Brooklyn Vegan his new album 'Possession' is him going 'pop' - which apparently means adding piano and keeping songs under 7 minutes. He's touring with Primus and somehow also running a side business painting pet portraits. The Primus collaboration came about because Les Claypool wanted a portrait of his dog, and they started jamming while the paint dried.",
                    "why_it_matters": "Even underground rock heroes are redefining what 'selling out' means, and pet portraits are apparently the new merch table.",
                    "conversation_starter": "Ty Segall says his new album is 'pop,' which for him means songs under 7 minutes, and he got the Primus tour by painting Les Claypool's dog.",
                    "source_name": "Brooklyn Vegan",
                    "source_url": "https://www.brooklynvegan.com/"
                },
                {
                    "title": "Superheaven Returns After 10-Year Silence",
                    "story": "Philadelphia post-grunge band Superheaven announced their first album in 10 years, explaining the decade-long silence by saying they 'got tired of being sad all the time.' The new record reportedly sounds 'exactly the same' as their 2015 album, which fans are celebrating rather than criticizing. Sometimes consistency is the move.",
                    "why_it_matters": "It's refreshingly honest about why bands disappear, and shows how nostalgia cycles are now fast enough that 10 years qualifies as a 'return.'",
                    "conversation_starter": "Superheaven is back after 10 years saying they got tired of being sad, and they made an album that sounds exactly like their old stuff on purpose.",
                    "source_name": "Brooklyn Vegan",
                    "source_url": "https://www.brooklynvegan.com/"
                }
            ]
        },
        {
            "title": "Food & Restaurants",
            "snippets": [
                {
                    "title": "Egyptian Walnut Chicken Makes Serious Eats' November List",
                    "story": "Serious Eats' editors picked Sharkaseya - an Egyptian-style Circassian chicken with rich, creamy walnut sauce - as one of November's must-try recipes. It's apparently an ancient dish that's having a moment because it's naturally gluten-free and high-protein, hitting every wellness trend without trying. The walnut sauce uses a mortar and pestle, making it feel like a historical reenactment.",
                    "why_it_matters": "Shows how food trends accidentally resurrect ancient recipes that happen to match modern dietary obsessions.",
                    "conversation_starter": "Serious Eats is pushing this ancient Egyptian chicken dish with walnut sauce that accidentally became a wellness food without trying.",
                    "source_name": "Serious Eats",
                    "source_url": "https://www.seriouseats.com/"
                }
            ]
        }
    ]
}


def create_real_digest():
    """Create digest from real November 2025 content."""
    print("\n✨ Creating Real November 2025 Digest\n")
    print("=" * 60)

    # Show what we're creating
    total_snippets = sum(len(cat['snippets']) for cat in REAL_CURATED_CONTENT['categories'])
    print(f"📰 Real content from: The Pudding, Dezeen, Pitchfork, Jacobin,")
    print(f"   SF Standard, Mission Local, Brooklyn Vegan, Serious Eats")
    print(f"📝 {len(REAL_CURATED_CONTENT['categories'])} categories, {total_snippets} snippets")
    print(f"📅 Date: {REAL_CURATED_CONTENT['date']}")
    print()

    # Generate the digest
    output_file = generate_digest(REAL_CURATED_CONTENT)

    print(f"\n✨ Real digest created with current content!")
    print(f"📂 Location: {output_file}")

    return output_file


if __name__ == "__main__":
    output_file = create_real_digest()

    print(f"\n💡 To send this digest:")
    print(f"   python src/send_email.py {output_file}")

    print(f"\n📊 Check feedback stats:")
    print(f"   curl http://localhost:5001/stats | python3 -m json.tool")
