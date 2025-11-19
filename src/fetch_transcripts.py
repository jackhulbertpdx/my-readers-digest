"""
YouTube Transcript Fetcher
Fetches transcripts from podcast episodes on YouTube.
"""

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
import re


# Podcast sources that are on YouTube
# For now, we'll accept video IDs manually or via URL
PODCAST_SOURCES = {
    "99% Invisible": {
        "channel": "@99percentinvisible",
        "category": "visual_arts",
        "description": "Design and architecture stories"
    },
    "Hard Fork": {
        "channel": "@hardfork",
        "category": "technology",
        "description": "NYT tech podcast with Kevin Roose & Casey Newton"
    },
    "Citations Needed": {
        "channel": "@CitationsNeededPodcast",
        "category": "socialism",
        "description": "Media criticism from left perspective"
    },
    "The Dig": {
        "channel": "@JacobinMag",
        "category": "socialism",
        "description": "Jacobin Radio's interview show"
    },
}


def extract_video_id(url_or_id: str) -> Optional[str]:
    """
    Extract YouTube video ID from various URL formats or return as-is if already an ID.

    Args:
        url_or_id: YouTube URL or video ID

    Returns:
        Video ID or None if invalid
    """
    # If it's already a video ID (11 characters, alphanumeric)
    if re.match(r'^[a-zA-Z0-9_-]{11}$', url_or_id):
        return url_or_id

    # Extract from various YouTube URL formats
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com\/embed\/([a-zA-Z0-9_-]{11})',
        r'youtube\.com\/v\/([a-zA-Z0-9_-]{11})',
    ]

    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)

    return None


def fetch_transcript(video_id: str, podcast_name: str = "Unknown") -> Optional[Dict[str, Any]]:
    """
    Fetch transcript for a YouTube video.

    Args:
        video_id: YouTube video ID
        podcast_name: Name of the podcast

    Returns:
        Dictionary with transcript data or None if unavailable
    """
    print(f"Fetching transcript for {podcast_name} (ID: {video_id})...")

    try:
        # Fetch transcript
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)

        # Combine all text
        full_transcript = " ".join([entry['text'] for entry in transcript_list])

        # Calculate duration
        duration_seconds = transcript_list[-1]['start'] + transcript_list[-1]['duration'] if transcript_list else 0

        transcript_data = {
            "video_id": video_id,
            "video_url": f"https://www.youtube.com/watch?v={video_id}",
            "podcast_name": podcast_name,
            "transcript": full_transcript,
            "duration_seconds": duration_seconds,
            "duration_minutes": round(duration_seconds / 60, 1),
            "fetched_at": datetime.now().isoformat(),
        }

        print(f"  ✓ Transcript fetched ({len(full_transcript)} characters, {transcript_data['duration_minutes']} minutes)")
        return transcript_data

    except TranscriptsDisabled:
        print(f"  ✗ Transcripts are disabled for this video")
        return None
    except NoTranscriptFound:
        print(f"  ✗ No transcript found for this video")
        return None
    except Exception as e:
        print(f"  ✗ Error fetching transcript: {str(e)}")
        return None


def fetch_transcripts_from_list(video_urls: List[str], source_name: str = "Unknown") -> List[Dict[str, Any]]:
    """
    Fetch transcripts for multiple videos.

    Args:
        video_urls: List of YouTube URLs or video IDs
        source_name: Name of the source/podcast

    Returns:
        List of transcript data dictionaries
    """
    transcripts = []

    for url in video_urls:
        video_id = extract_video_id(url)

        if not video_id:
            print(f"  ✗ Invalid YouTube URL or ID: {url}")
            continue

        transcript = fetch_transcript(video_id, source_name)
        if transcript:
            transcripts.append(transcript)

    return transcripts


def save_transcripts(transcripts: List[Dict[str, Any]], output_dir: str = "data/raw_content"):
    """
    Save transcripts to JSON file.

    Args:
        transcripts: List of transcript dictionaries
        output_dir: Directory to save the transcripts
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_path / f"transcripts_{timestamp}.json"

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(transcripts, f, indent=2, ensure_ascii=False)

    print(f"\n💾 Transcripts saved to: {filename}")
    return filename


def load_video_urls_from_file(filepath: str) -> Dict[str, List[str]]:
    """
    Load video URLs from a text file organized by podcast.

    Expected format:
    # Podcast Name
    https://youtube.com/watch?v=...
    https://youtube.com/watch?v=...

    # Another Podcast
    https://youtube.com/watch?v=...

    Args:
        filepath: Path to the text file

    Returns:
        Dictionary with podcast names as keys and lists of URLs as values
    """
    video_dict = {}
    current_podcast = None

    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Check if it's a header
            if line.startswith('#'):
                current_podcast = line.lstrip('#').strip()
                video_dict[current_podcast] = []
            # Otherwise it's a URL
            elif current_podcast:
                video_dict[current_podcast].append(line)

    return video_dict


if __name__ == "__main__":
    print("\n🎥 YouTube Transcript Fetcher\n")
    print("=" * 60)
    print("\nThis script fetches transcripts from YouTube videos.")
    print("\nUsage options:")
    print("  1. Create a 'video_urls.txt' file with URLs")
    print("  2. Or edit this script to add URLs directly\n")
    print("=" * 60)

    # Example: Fetch a single video
    # Uncomment and add a real video ID or URL to test
    # example_video_id = "dQw4w9WgXcQ"  # Replace with actual video ID
    # transcript = fetch_transcript(example_video_id, "Test Podcast")

    # Example: Fetch from a list
    # video_urls = [
    #     "https://www.youtube.com/watch?v=VIDEO_ID_1",
    #     "https://www.youtube.com/watch?v=VIDEO_ID_2",
    # ]
    # transcripts = fetch_transcripts_from_list(video_urls, "99% Invisible")
    # save_transcripts(transcripts)

    # Check if video_urls.txt exists
    urls_file = Path("video_urls.txt")
    if urls_file.exists():
        print("\n📄 Found video_urls.txt file")
        video_dict = load_video_urls_from_file(urls_file)

        all_transcripts = []
        for podcast_name, urls in video_dict.items():
            print(f"\n📂 {podcast_name}")
            transcripts = fetch_transcripts_from_list(urls, podcast_name)
            all_transcripts.extend(transcripts)

        if all_transcripts:
            save_transcripts(all_transcripts)
            print(f"\n✨ Total transcripts fetched: {len(all_transcripts)}")
        else:
            print("\n⚠️  No transcripts were fetched")
    else:
        print("\n💡 To use this script:")
        print("   1. Create a 'video_urls.txt' file in the project root")
        print("   2. Add YouTube URLs organized by podcast (see example below)")
        print("\nExample format for video_urls.txt:")
        print("-" * 60)
        print("# 99% Invisible")
        print("https://www.youtube.com/watch?v=VIDEO_ID_1")
        print("https://www.youtube.com/watch?v=VIDEO_ID_2")
        print("")
        print("# Hard Fork")
        print("https://www.youtube.com/watch?v=VIDEO_ID_3")
        print("-" * 60)
