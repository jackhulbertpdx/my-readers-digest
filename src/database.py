"""
Database Module - MotherDuck Integration
Handles all database operations for newsletters and feedback events.
"""

import duckdb
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()


class DigestDatabase:
    """Manages MotherDuck database connections and operations."""

    def __init__(self, motherduck_token: Optional[str] = None):
        """
        Initialize database connection.

        Args:
            motherduck_token: MotherDuck authentication token
        """
        self.token = motherduck_token or os.getenv('MOTHERDUCK_TOKEN')

        if not self.token:
            print("⚠️  Warning: No MotherDuck token found. Using local DuckDB.")
            self.connection_string = 'local.duckdb'
        else:
            # Connect to MotherDuck - it will create the database if it doesn't exist
            self.connection_string = f'md:?motherduck_token={self.token}'

        self.conn = None
        self.db_name = 'my_readers_digest'

    def connect(self):
        """Establish database connection."""
        try:
            self.conn = duckdb.connect(self.connection_string)

            # If using MotherDuck, create/use the my_readers_digest database
            if self.token:
                try:
                    self.conn.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_name}")
                    self.conn.execute(f"USE {self.db_name}")
                    print(f"✓ Connected to MotherDuck database: {self.db_name}")
                except Exception as e:
                    print(f"⚠️  Note: {str(e)}")
                    print(f"✓ Connected to database")
            else:
                print(f"✓ Connected to local database")

            return True
        except Exception as e:
            print(f"❌ Database connection error: {str(e)}")
            return False

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            print("✓ Database connection closed")

    def initialize_schema(self):
        """Create database schema if it doesn't exist."""
        if not self.conn:
            print("❌ Not connected to database")
            return False

        try:
            # Create newsletters table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS main.newsletters (
                    id VARCHAR PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    title VARCHAR,
                    topics JSON,
                    html_content TEXT,
                    send_status VARCHAR DEFAULT 'draft',
                    sent_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create events table for feedback
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS main.events (
                    id VARCHAR PRIMARY KEY,
                    newsletter_id VARCHAR,
                    snippet_id VARCHAR,
                    snippet_title VARCHAR,
                    source_url VARCHAR,
                    source_name VARCHAR,
                    event_type VARCHAR,
                    user_email VARCHAR,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create source_scores table for tracking performance
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS main.source_scores (
                    source_url VARCHAR PRIMARY KEY,
                    source_name VARCHAR,
                    thumbs_up_count INTEGER DEFAULT 0,
                    thumbs_down_count INTEGER DEFAULT 0,
                    score DECIMAL DEFAULT 0.0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create topic_scores table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS main.topic_scores (
                    topic VARCHAR PRIMARY KEY,
                    total_thumbs_up INTEGER DEFAULT 0,
                    total_thumbs_down INTEGER DEFAULT 0,
                    score DECIMAL DEFAULT 0.0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create sent_articles table to prevent duplicates
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS main.sent_articles (
                    article_url VARCHAR PRIMARY KEY,
                    article_title VARCHAR,
                    source_name VARCHAR,
                    sent_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    newsletter_id VARCHAR
                )
            """)

            print("✓ Database schema initialized")
            return True

        except Exception as e:
            print(f"❌ Schema initialization error: {str(e)}")
            return False

    def store_newsletter(
        self,
        newsletter_id: str,
        title: str,
        topics: List[Dict[str, Any]]
    ) -> bool:
        """
        Store a newsletter in the database.

        Args:
            newsletter_id: Unique identifier for the newsletter
            title: Newsletter title
            topics: List of topic dictionaries with metadata

        Returns:
            True if successful, False otherwise
        """
        if not self.conn:
            print("❌ Not connected to database")
            return False

        try:
            self.conn.execute("""
                INSERT INTO main.newsletters (id, title, topics, timestamp)
                VALUES (?, ?, ?, ?)
            """, [newsletter_id, title, json.dumps(topics), datetime.now()])

            print(f"✓ Newsletter stored: {newsletter_id}")
            return True

        except Exception as e:
            print(f"❌ Error storing newsletter: {str(e)}")
            return False

    def get_recent_newsletters(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get recent newsletters from the database.

        Args:
            limit: Number of recent newsletters to retrieve

        Returns:
            List of newsletter dictionaries
        """
        if not self.conn:
            return []

        try:
            result = self.conn.execute("""
                SELECT id, title, topics, timestamp
                FROM main.newsletters
                ORDER BY timestamp DESC
                LIMIT ?
            """, [limit]).fetchall()

            newsletters = []
            for row in result:
                newsletters.append({
                    'id': row[0],
                    'title': row[1],
                    'topics': row[2],  # JSON string
                    'timestamp': row[3]
                })

            return newsletters

        except Exception as e:
            print(f"⚠️  Error getting recent newsletters: {str(e)}")
            return []

    def record_feedback_event(
        self,
        newsletter_id: str,
        snippet_id: str,
        event_type: str,  # 'thumbs_up' or 'thumbs_down'
        source_name: str,
        source_url: str,
        snippet_title: str = None,
        topic: str = None,
        user_email: str = None
    ) -> bool:
        """
        Record a feedback event.

        Args:
            newsletter_id: ID of the newsletter
            snippet_id: ID of the specific snippet
            event_type: Type of feedback ('thumbs_up' or 'thumbs_down')
            source_name: Name of the content source
            source_url: URL of the source article
            snippet_title: Title of the snippet (optional)
            topic: Topic/category of the snippet (optional)
            user_email: Email of user providing feedback (optional)

        Returns:
            True if successful, False otherwise
        """
        if not self.conn:
            print("❌ Not connected to database")
            return False

        try:
            event_id = f"{newsletter_id}_{snippet_id}_{datetime.now().timestamp()}"

            # Insert event with new schema
            self.conn.execute("""
                INSERT INTO main.events
                (id, newsletter_id, snippet_id, snippet_title, source_url, source_name,
                 event_type, user_email, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [event_id, newsletter_id, snippet_id, snippet_title, source_url,
                  source_name, event_type, user_email, datetime.now()])

            # Update source scores (now using source_url)
            self._update_source_score(source_url, source_name, event_type)

            # Update topic scores if provided
            if topic:
                self._update_topic_score(topic, event_type)

            print(f"✓ Feedback recorded: {event_type} for {source_name}")
            return True

        except Exception as e:
            print(f"❌ Error recording feedback: {str(e)}")
            return False

    def _update_source_score(self, source_url: str, source_name: str, event_type: str):
        """Update source score based on feedback."""
        try:
            # Check if source exists
            result = self.conn.execute(
                "SELECT * FROM main.source_scores WHERE source_url = ?",
                [source_url]
            ).fetchone()

            if result:
                # Update existing record
                if event_type == 'thumbs_up':
                    self.conn.execute("""
                        UPDATE main.source_scores
                        SET thumbs_up_count = thumbs_up_count + 1,
                            score = (thumbs_up_count + 1.0) / (thumbs_up_count + thumbs_down_count + 2.0),
                            last_updated = ?
                        WHERE source_url = ?
                    """, [datetime.now(), source_url])
                else:
                    self.conn.execute("""
                        UPDATE main.source_scores
                        SET thumbs_down_count = thumbs_down_count + 1,
                            score = (thumbs_up_count + 0.0) / (thumbs_up_count + thumbs_down_count + 2.0),
                            last_updated = ?
                        WHERE source_url = ?
                    """, [datetime.now(), source_url])
            else:
                # Insert new record
                thumbs_up = 1 if event_type == 'thumbs_up' else 0
                thumbs_down = 1 if event_type == 'thumbs_down' else 0
                score = thumbs_up / (thumbs_up + thumbs_down + 1.0)

                self.conn.execute("""
                    INSERT INTO main.source_scores
                    (source_url, source_name, thumbs_up_count, thumbs_down_count, score, last_updated)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, [source_url, source_name, thumbs_up, thumbs_down, score, datetime.now()])

        except Exception as e:
            print(f"⚠️  Error updating source score: {str(e)}")

    def _update_topic_score(self, topic: str, event_type: str):
        """Update topic score based on feedback."""
        try:
            # Check if topic exists
            result = self.conn.execute(
                "SELECT * FROM main.topic_scores WHERE topic = ?",
                [topic]
            ).fetchone()

            if result:
                # Update existing record
                if event_type == 'thumbs_up':
                    self.conn.execute("""
                        UPDATE main.topic_scores
                        SET total_thumbs_up = total_thumbs_up + 1,
                            score = (total_thumbs_up + 1.0) / (total_thumbs_up + total_thumbs_down + 2.0),
                            last_updated = ?
                        WHERE topic = ?
                    """, [datetime.now(), topic])
                else:
                    self.conn.execute("""
                        UPDATE main.topic_scores
                        SET total_thumbs_down = total_thumbs_down + 1,
                            score = (total_thumbs_up + 0.0) / (total_thumbs_up + total_thumbs_down + 2.0),
                            last_updated = ?
                        WHERE topic = ?
                    """, [datetime.now(), topic])
            else:
                # Insert new record
                thumbs_up = 1 if event_type == 'thumbs_up' else 0
                thumbs_down = 1 if event_type == 'thumbs_down' else 0
                score = thumbs_up / (thumbs_up + thumbs_down + 1.0)

                self.conn.execute("""
                    INSERT INTO main.topic_scores (topic, total_thumbs_up, total_thumbs_down, score, last_updated)
                    VALUES (?, ?, ?, ?, ?)
                """, [topic, thumbs_up, thumbs_down, score, datetime.now()])

        except Exception as e:
            print(f"⚠️  Error updating topic score: {str(e)}")

    def get_source_scores(self) -> List[Dict[str, Any]]:
        """Get all source scores, ordered by score (highest first)."""
        if not self.conn:
            return []

        try:
            result = self.conn.execute("""
                SELECT source_name, total_thumbs_up, total_thumbs_down, score
                FROM main.source_scores
                ORDER BY score DESC
            """).fetchall()

            return [
                {
                    'source_name': row[0],
                    'thumbs_up': row[1],
                    'thumbs_down': row[2],
                    'score': row[3]
                }
                for row in result
            ]

        except Exception as e:
            print(f"❌ Error getting source scores: {str(e)}")
            return []

    def get_topic_scores(self) -> List[Dict[str, Any]]:
        """Get all topic scores, ordered by score (highest first)."""
        if not self.conn:
            return []

        try:
            result = self.conn.execute("""
                SELECT topic, total_thumbs_up, total_thumbs_down, score
                FROM main.topic_scores
                ORDER BY score DESC
            """).fetchall()

            return [
                {
                    'topic': row[0],
                    'thumbs_up': row[1],
                    'thumbs_down': row[2],
                    'score': row[3]
                }
                for row in result
            ]

        except Exception as e:
            print(f"❌ Error getting topic scores: {str(e)}")
            return []

    def mark_newsletter_sent(self, newsletter_id: str) -> bool:
        """Mark a newsletter as sent."""
        if not self.conn:
            return False

        try:
            self.conn.execute("""
                UPDATE main.newsletters
                SET sent = TRUE, sent_at = ?
                WHERE id = ?
            """, [datetime.now(), newsletter_id])

            print(f"✓ Newsletter marked as sent: {newsletter_id}")
            return True

        except Exception as e:
            print(f"❌ Error marking newsletter as sent: {str(e)}")
            return False

    def mark_articles_sent(self, articles: List[Dict[str, str]], newsletter_id: str) -> bool:
        """
        Mark articles as sent to prevent future duplicates.

        Args:
            articles: List of article dicts with 'link', 'title', and 'source' keys
            newsletter_id: ID of the newsletter these articles were sent in

        Returns:
            True if successful, False otherwise
        """
        if not self.conn:
            return False

        try:
            for article in articles:
                url = article.get('link', '')
                title = article.get('title', '')
                source = article.get('source', '')

                if url:  # Only track if we have a URL
                    self.conn.execute("""
                        INSERT INTO main.sent_articles (article_url, article_title, source_name, newsletter_id, sent_date)
                        VALUES (?, ?, ?, ?, ?)
                        ON CONFLICT (article_url) DO NOTHING
                    """, [url, title, source, newsletter_id, datetime.now()])

            print(f"✓ Marked {len(articles)} articles as sent")
            return True

        except Exception as e:
            print(f"❌ Error marking articles as sent: {str(e)}")
            return False

    def get_sent_article_urls(self, days_back: int = 14) -> set:
        """
        Get URLs of articles that have been sent in the last N days.

        Args:
            days_back: Number of days to look back (default 14)

        Returns:
            Set of article URLs that have been sent
        """
        if not self.conn:
            return set()

        try:
            result = self.conn.execute(f"""
                SELECT article_url
                FROM main.sent_articles
                WHERE sent_date >= CURRENT_TIMESTAMP - INTERVAL '{days_back}' DAY
            """).fetchall()

            sent_urls = {row[0] for row in result}
            print(f"✓ Found {len(sent_urls)} articles sent in last {days_back} days")
            return sent_urls

        except Exception as e:
            print(f"❌ Error getting sent article URLs: {str(e)}")
            return set()

    def is_article_sent(self, article_url: str, days_back: int = 14) -> bool:
        """
        Check if an article has been sent in the last N days.

        Args:
            article_url: URL of the article to check
            days_back: Number of days to look back (default 14)

        Returns:
            True if article was sent, False otherwise
        """
        if not self.conn:
            return False

        try:
            result = self.conn.execute(f"""
                SELECT COUNT(*)
                FROM main.sent_articles
                WHERE article_url = ?
                AND sent_date >= CURRENT_TIMESTAMP - INTERVAL '{days_back}' DAY
            """, [article_url]).fetchone()

            return result[0] > 0

        except Exception as e:
            print(f"❌ Error checking if article was sent: {str(e)}")
            return False


if __name__ == "__main__":
    # Test database connection and schema
    print("\n🗄️  Testing Database Connection\n")
    print("=" * 60)

    db = DigestDatabase()

    if db.connect():
        print("\n📋 Initializing schema...")
        if db.initialize_schema():
            print("\n✨ Database is ready!")

            # Show current scores
            print("\n📊 Current Source Scores:")
            scores = db.get_source_scores()
            if scores:
                for score in scores:
                    print(f"  {score['source_name']}: {score['score']:.2f} "
                          f"(👍 {score['thumbs_up']} / 👎 {score['thumbs_down']})")
            else:
                print("  No scores yet")

        db.close()
    else:
        print("\n❌ Database connection failed")
