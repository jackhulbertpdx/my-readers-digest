"""
Automated YouTube Podcast/Video Transcript Fetcher
Automatically fetches latest videos from YouTube channels and gets their transcripts.
No manual video_urls.txt required!
"""

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
import feedparser
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# YouTube channels for podcasts
# Format: Channel ID (from YouTube channel page URL)
PODCAST_CHANNELS = {
    "visual_arts": [
        {
            "name": "99% Invisible",
            "channel_id": "UCVMF2HD4ZgC0QHpU9Yq5Xrw",  # 99% Invisible
            "category": "visual_arts"
        },
    ],
    "technology": [
        {
            "name": "Hard Fork",
            "channel_id": "UCZcR2SVWaGWNlMqPxvQS3vw",  # Hard Fork NYT
            "category": "technology"
        },
    ],
    "socialism": [
        {
            "name": "Citations Needed",
            "channel_id": "UCBtvdjob_29m85wjfQS1ALg",  # Citations Needed
            "category": "socialism"
        },
        {
            "name": "The Dig",
            "channel_id": "UCsJXsq80UM8w_Nv4BlRZ--Q",  # Jacobin/The Dig
            "category": "socialism"
        },
    ],
    "music": [
        {
            "name": "Anthony Fantano",
            "channel_id": "UCnxQ8o9RpqxGF2oLHcCn9VQ",  # Anthony Fantano
            "category": "music"
        },
    ],
    "cooking": [
        {
            "name": "Gastropod",
            "channel_id": "UCH0pN2RzL-r_oI5nvHKxhGw",  # Gastropod
            "category": "cooking"
        },
    ],
}


def create_requests_session() -> requests.Session:
    """Create a requests session with retry logic."""
    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "OPTIONS"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Accept': 'application/rss+xml, application/xml, text/xml, */*',
    })

    return session


def get_channel_latest_videos(channel_id: str, channel_name: str, days_back: int = 14) -> List[str]:
    """
    Get latest video IDs from a YouTube channel's RSS feed.

    Args:
        channel_id: YouTube channel ID
        channel_name: Name of the channel (for logging)
        days_back: Number of days to look back for videos

    Returns:
        List of video IDs
    """
    print(f"Fetching latest videos from {channel_name}...")

    feed_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"

    try:
        session = create_requests_session()
        response = session.get(feed_url, timeout=10)
        response.raise_for_status()

        feed = feedparser.parse(response.content)

        if not feed.entries:
            print(f"  ⚠️  No videos found in channel")
            return []

        # Calculate cutoff date
        cutoff_date = datetime.now() - timedelta(days=days_back)

        video_ids = []
        for entry in feed.entries:
            # Parse publish date
            pub_date = None
            try:
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6])
            except (TypeError, ValueError):
                pass

            # Skip if too old
            if pub_date and pub_date < cutoff_date:
                continue

            # Extract video ID from URL
            video_url = entry.get('link', '')
            match = re.search(r'watch\?v=([a-zA-Z0-9_-]{11})', video_url)

            if match:
                video_ids.append(match.group(1))

        print(f"  ✓ Found {len(video_ids)} recent videos")
        return video_ids

    except Exception as e:
        print(f"  ✗ Error fetching channel: {type(e).__name__}: {str(e)}")
        return []


def fetch_transcript(video_id: str, podcast_name: str, category: str) -> Optional[Dict[str, Any]]:
    """
    Fetch transcript for a YouTube video.

    Args:
        video_id: YouTube video ID
        podcast_name: Name of the podcast
        category: Content category

    Returns:
        Dictionary with transcript data or None if unavailable
    """
    try:
        # Fetch transcript
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)

        # Combine all text
        full_transcript = " ".join([entry['text'] for entry in transcript_list])

        # Calculate duration
        duration_seconds = transcript_list[-1]['start'] + transcript_list[-1]['duration'] if transcript_list else 0

        # Get video title (if available from transcript API)
        video_url = f"https://www.youtube.com/watch?v={video_id}"

        transcript_data = {
            "video_id": video_id,
            "video_url": video_url,
            "podcast_name": podcast_name,
            "category": category,
            "transcript": full_transcript,
            "duration_seconds": duration_seconds,
            "duration_minutes": round(duration_seconds / 60, 1),
            "fetched_at": datetime.now().isoformat(),
            "source": podcast_name,
            "title": f"{podcast_name} Episode",  # Could be enhanced with video title
        }

        return transcript_data

    except TranscriptsDisabled:
        return None
    except NoTranscriptFound:
        return None
    except Exception as e:
        print(f"    ⚠️  Error fetching transcript for {video_id}: {str(e)}")
        return None


def fetch_all_podcast_transcripts(days_back: int = 14, max_per_channel: int = 3) -> Dict[str, List[Dict[str, Any]]]:
    """
    Fetch transcripts from all configured podcast channels.

    Args:
        days_back: Number of days to look back for videos
        max_per_channel: Maximum videos to fetch per channel

    Returns:
        Dictionary with categories as keys and lists of transcript data as values
    """
    print("\n🎙️  Fetching Podcast Transcripts from YouTube\n")
    print("=" * 60)

    all_transcripts = {}

    for category, channels in PODCAST_CHANNELS.items():
        print(f"\n📂 {category.upper().replace('_', ' ')}")

        category_transcripts = []

        for channel in channels:
            channel_name = channel['name']
            channel_id = channel['channel_id']

            # Get latest video IDs from channel
            video_ids = get_channel_latest_videos(channel_id, channel_name, days_back)

            # Limit to max_per_channel
            video_ids = video_ids[:max_per_channel]

            if not video_ids:
                continue

            print(f"  Fetching transcripts for {len(video_ids)} videos...")

            # Fetch transcripts
            for i, video_id in enumerate(video_ids, 1):
                print(f"    [{i}/{len(video_ids)}] {video_id}...", end=" ")

                transcript = fetch_transcript(video_id, channel_name, category)

                if transcript:
                    category_transcripts.append(transcript)
                    print("✓")
                else:
                    print("✗ (no transcript)")

                # Be polite with rate limiting
                time.sleep(1)

        if category_transcripts:
            all_transcripts[category] = category_transcripts
            print(f"  Total: {len(category_transcripts)} transcripts")

    return all_transcripts


def save_transcripts(transcripts: Dict[str, List[Dict[str, Any]]], output_dir: str = "data/raw_content"):
    """
    Save transcripts to JSON file.

    Args:
        transcripts: Dictionary of categorized transcripts
        output_dir: Directory to save the transcripts
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_path / f"podcast_transcripts_{timestamp}.json"

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(transcripts, f, indent=2, ensure_ascii=False)

    print(f"\n💾 Transcripts saved to: {filename}")
    return filename


if __name__ == "__main__":
    # Fetch transcripts from the last 14 days, max 3 videos per channel
    transcripts = fetch_all_podcast_transcripts(days_back=14, max_per_channel=3)

    if transcripts:
        save_transcripts(transcripts)

        # Print summary
        total_transcripts = sum(len(t) for t in transcripts.values())
        print(f"\n✨ Total transcripts fetched: {total_transcripts}")

        for category, trans_list in transcripts.items():
            print(f"   {category}: {len(trans_list)} transcripts")
    else:
        print("\n⚠️  No transcripts were fetched")
