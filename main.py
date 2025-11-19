#!/usr/bin/env python3
"""
My Readers Digest - Weekly Digest Generator
Main entry point for the digest creation workflow.
"""

import sys
from pathlib import Path
import webbrowser

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from fetch_content import fetch_all_feeds, save_content
from generate_digest import create_sample_digest, generate_digest
from send_email import send_digest_email, test_email_config


def print_header():
    """Print a nice header."""
    print("\n" + "=" * 60)
    print("✨  MY READERS DIGEST - Weekly Digest Generator")
    print("=" * 60 + "\n")


def print_menu():
    """Print the main menu."""
    print("\nWhat would you like to do?\n")
    print("  1. Fetch RSS content from sources")
    print("  2. Fetch podcast transcripts from YouTube (automated)")
    print("  3. Generate sample digest (for testing)")
    print("  4. Preview digest in browser")
    print("  5. Send digest via email")
    print("  6. Test email configuration")
    print("  7. Full workflow (fetch RSS + podcasts + generate + preview)")
    print("  0. Exit")
    print()


def fetch_rss_content():
    """Fetch RSS content from all sources."""
    print("\n📡 Fetching RSS Content\n")
    print("-" * 60)

    days = input("How many days back should we fetch? [7]: ").strip()
    days = int(days) if days else 7

    content = fetch_all_feeds(days_back=days)
    filepath = save_content(content)

    print(f"\n✨ Success! Content saved to: {filepath}")
    input("\nPress Enter to continue...")


def fetch_podcast_transcripts():
    """Fetch podcast transcripts from YouTube automatically."""
    print("\n🎙️  Fetching Podcast Transcripts from YouTube\n")
    print("-" * 60)

    days = input("How many days back should we fetch? [14]: ").strip()
    days = int(days) if days else 14

    max_vids = input("Max videos per podcast channel? [3]: ").strip()
    max_vids = int(max_vids) if max_vids else 3

    from fetch_podcast_transcripts import fetch_all_podcast_transcripts, save_transcripts

    transcripts = fetch_all_podcast_transcripts(days_back=days, max_per_channel=max_vids)

    if transcripts:
        filepath = save_transcripts(transcripts)
        total = sum(len(t) for t in transcripts.values())
        print(f"\n✨ Success! {total} transcripts saved to: {filepath}")
    else:
        print("\n⚠️  No transcripts were fetched")

    input("\nPress Enter to continue...")


def generate_sample():
    """Generate a sample digest for testing."""
    print("\n📝 Generating Sample Digest\n")
    print("-" * 60)

    output_file = create_sample_digest()

    print(f"\n✨ Sample digest created!")
    print(f"📂 Location: {output_file}")

    if input("\nOpen in browser? (y/n): ").lower() == 'y':
        webbrowser.open(f"file://{output_file.absolute()}")

    input("\nPress Enter to continue...")


def preview_digest():
    """Preview the latest digest in browser."""
    print("\n👀 Preview Digest\n")
    print("-" * 60)

    output_dir = Path("output")
    if not output_dir.exists():
        print("❌ No output directory found. Generate a digest first!")
        input("\nPress Enter to continue...")
        return

    # Find most recent digest
    digests = sorted(output_dir.glob("digest_*.html"), reverse=True)

    if not digests:
        print("❌ No digests found. Generate one first!")
        input("\nPress Enter to continue...")
        return

    latest = digests[0]
    print(f"Opening: {latest}")
    webbrowser.open(f"file://{latest.absolute()}")

    input("\nPress Enter to continue...")


def send_email():
    """Send digest via email."""
    print("\n📧 Send Digest via Email\n")
    print("-" * 60)

    output_dir = Path("output")
    if not output_dir.exists():
        print("❌ No output directory found. Generate a digest first!")
        input("\nPress Enter to continue...")
        return

    # Find most recent digest
    digests = sorted(output_dir.glob("digest_*.html"), reverse=True)

    if not digests:
        print("❌ No digests found. Generate one first!")
        input("\nPress Enter to continue...")
        return

    # List available digests
    print("Available digests:")
    for i, digest in enumerate(digests[:5], 1):
        print(f"  {i}. {digest.name}")

    choice = input("\nWhich digest to send? [1]: ").strip()
    choice = int(choice) if choice else 1

    if 1 <= choice <= len(digests):
        selected = digests[choice - 1]
        print(f"\nSending: {selected.name}")

        if input("Confirm send? (y/n): ").lower() == 'y':
            success = send_digest_email(selected)
            if success:
                print("\n✨ Email sent!")
            else:
                print("\n❌ Failed to send email")
    else:
        print("Invalid choice")

    input("\nPress Enter to continue...")


def test_email():
    """Test email configuration."""
    print("\n🔧 Test Email Configuration\n")
    print("-" * 60 + "\n")

    test_email_config()

    input("\nPress Enter to continue...")


def full_workflow():
    """Run the full workflow."""
    print("\n🚀 Full Workflow\n")
    print("-" * 60)
    print("\nThis will:")
    print("  1. Fetch RSS content")
    print("  2. Fetch podcast transcripts")
    print("  3. Generate a sample digest")
    print("  4. Preview in browser")
    print()

    if input("Continue? (y/n): ").lower() != 'y':
        return

    # Fetch RSS content
    print("\n📡 Step 1: Fetching RSS content...")
    content = fetch_all_feeds(days_back=7)
    save_content(content)

    # Fetch podcast transcripts
    print("\n🎙️  Step 2: Fetching podcast transcripts...")
    from fetch_podcast_transcripts import fetch_all_podcast_transcripts, save_transcripts
    transcripts = fetch_all_podcast_transcripts(days_back=14, max_per_channel=3)
    if transcripts:
        save_transcripts(transcripts)
        print("  ✓ Podcast transcripts saved")
    else:
        print("  ℹ️  No podcast transcripts fetched (continuing anyway)")

    # Generate sample digest
    print("\n📝 Step 3: Generating sample digest...")
    output_file = create_sample_digest()

    # Preview
    print("\n👀 Step 4: Opening in browser...")
    webbrowser.open(f"file://{output_file.absolute()}")

    print("\n✨ Workflow complete!")
    print(f"\nNext steps:")
    print("  - Review the digest in your browser")
    print("  - If it looks good, use option 5 to send via email")
    print("  - Set up .env file for email sending (see .env.example)")

    input("\nPress Enter to continue...")


def main():
    """Main function."""
    while True:
        print_header()
        print_menu()

        try:
            choice = input("Enter your choice: ").strip()

            if choice == "0":
                print("\n👋 Goodbye!\n")
                break
            elif choice == "1":
                fetch_rss_content()
            elif choice == "2":
                fetch_podcast_transcripts()
            elif choice == "3":
                generate_sample()
            elif choice == "4":
                preview_digest()
            elif choice == "5":
                send_email()
            elif choice == "6":
                test_email()
            elif choice == "7":
                full_workflow()
            else:
                print("\n❌ Invalid choice. Please try again.")
                input("\nPress Enter to continue...")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
