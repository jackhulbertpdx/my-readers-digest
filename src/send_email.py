"""
Email Sender
Sends HTML digest via email using Gmail SMTP.
Marks articles as sent after successful delivery.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Optional
import os
import json
from dotenv import load_dotenv
from database import DigestDatabase


def send_digest_email(
    html_file: Path,
    recipient_email: Optional[str] = None,
    sender_email: Optional[str] = None,
    sender_password: Optional[str] = None,
    subject: str = "✨ Jack of All Trades - Your Daily Digest"
) -> bool:
    """
    Send HTML digest via email.

    Args:
        html_file: Path to the HTML file to send
        recipient_email: Recipient's email (defaults to env var EMAIL_TO)
        sender_email: Sender's email (defaults to env var EMAIL_FROM)
        sender_password: Sender's password (defaults to env var EMAIL_PASSWORD)
        subject: Email subject line

    Returns:
        True if sent successfully, False otherwise
    """
    # Load environment variables
    load_dotenv()

    # Get email config from env vars if not provided
    sender_email = sender_email or os.getenv('EMAIL_FROM')
    recipient_email = recipient_email or os.getenv('EMAIL_TO')
    sender_password = sender_password or os.getenv('EMAIL_PASSWORD')

    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))

    # Validate required fields
    if not all([sender_email, recipient_email, sender_password]):
        print("❌ Error: Missing email configuration")
        print("   Please set EMAIL_FROM, EMAIL_TO, and EMAIL_PASSWORD in .env file")
        return False

    # Read HTML content
    try:
        with open(html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except FileNotFoundError:
        print(f"❌ Error: HTML file not found: {html_file}")
        return False

    # Create message
    message = MIMEMultipart('alternative')
    message['Subject'] = subject
    message['From'] = sender_email
    message['To'] = recipient_email

    # Add plain text version (fallback)
    text_content = """
    This is your weekly Jack of All Trades digest.
    Please view this email in an HTML-capable email client.
    """
    text_part = MIMEText(text_content, 'plain')
    html_part = MIMEText(html_content, 'html')

    message.attach(text_part)
    message.attach(html_part)

    # Send email
    try:
        print(f"\n📧 Sending email...")
        print(f"   From: {sender_email}")
        print(f"   To: {recipient_email}")
        print(f"   Server: {smtp_server}:{smtp_port}")

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()  # Secure the connection
            server.login(sender_email, sender_password)
            server.send_message(message)

        print("✓ Email sent successfully!")

        # Mark articles as sent in database to prevent duplicates
        try:
            articles_file = Path("output/sent_articles.json")
            if articles_file.exists():
                with open(articles_file, 'r', encoding='utf-8') as f:
                    sent_data = json.load(f)

                newsletter_id = sent_data.get('newsletter_id', '')
                articles = sent_data.get('articles', [])

                if articles:
                    db = DigestDatabase()
                    if db.connect():
                        db.initialize_schema()
                        db.mark_articles_sent(articles, newsletter_id)
                        db.close()
                        print(f"✓ Marked {len(articles)} articles as sent in database")
        except Exception as e:
            print(f"⚠️  Could not mark articles as sent: {str(e)}")
            # Don't fail the whole operation if this fails

        return True

    except smtplib.SMTPAuthenticationError:
        print("❌ Error: Authentication failed")
        print("   For Gmail:")
        print("   1. Enable 2-factor authentication on your Google account")
        print("   2. Generate an App Password at: https://myaccount.google.com/apppasswords")
        print("   3. Use the App Password (not your regular password) in .env")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ Error sending email: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False


def test_email_config() -> bool:
    """
    Test email configuration without sending a full digest.

    Returns:
        True if configuration is valid, False otherwise
    """
    load_dotenv()

    required_vars = ['EMAIL_FROM', 'EMAIL_TO', 'EMAIL_PASSWORD']
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Create a .env file with these variables")
        print("   See .env.example for the format")
        return False

    print("✓ Email configuration found")
    print(f"   From: {os.getenv('EMAIL_FROM')}")
    print(f"   To: {os.getenv('EMAIL_TO')}")
    print(f"   Server: {os.getenv('SMTP_SERVER', 'smtp.gmail.com')}")
    return True


if __name__ == "__main__":
    import sys

    print("\n📧 Email Sender\n")
    print("=" * 60)

    # Check if HTML file is provided
    if len(sys.argv) > 1:
        html_file = Path(sys.argv[1])

        if not html_file.exists():
            print(f"❌ File not found: {html_file}")
            sys.exit(1)

        # Send the email
        success = send_digest_email(html_file)
        sys.exit(0 if success else 1)
    else:
        # Test configuration
        print("Testing email configuration...\n")
        if test_email_config():
            print("\n💡 To send an email, run:")
            print("   python src/send_email.py path/to/digest.html")
        else:
            print("\n❌ Please configure email settings first")
            sys.exit(1)
