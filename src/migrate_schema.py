"""
Database Schema Migration Script
Adds new columns to existing tables without losing data.
"""

from database import DigestDatabase
import os
from dotenv import load_dotenv

load_dotenv()

def migrate_schema():
    """Migrate database schema to new version."""
    print("\n🔄 Starting Database Migration\n")
    print("=" * 60)

    db = DigestDatabase()
    if not db.connect():
        print("❌ Could not connect to database")
        return False

    try:
        # Migrate newsletters table
        print("\n📋 Migrating newsletters table...")
        try:
            db.conn.execute("ALTER TABLE main.newsletters ADD COLUMN html_content TEXT")
            print("  ✓ Added html_content column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  html_content column already exists")
            else:
                print(f"  ❌ Error adding html_content: {e}")

        try:
            db.conn.execute("ALTER TABLE main.newsletters ADD COLUMN send_status VARCHAR DEFAULT 'draft'")
            print("  ✓ Added send_status column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  send_status column already exists")
            else:
                print(f"  ❌ Error adding send_status: {e}")

        try:
            db.conn.execute("ALTER TABLE main.newsletters ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            print("  ✓ Added created_at column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  created_at column already exists")
            else:
                print(f"  ❌ Error adding created_at: {e}")

        # Migrate events table
        print("\n📊 Migrating events table...")
        try:
            db.conn.execute("ALTER TABLE main.events ADD COLUMN snippet_title VARCHAR")
            print("  ✓ Added snippet_title column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  snippet_title column already exists")
            else:
                print(f"  ❌ Error adding snippet_title: {e}")

        try:
            db.conn.execute("ALTER TABLE main.events ADD COLUMN source_url VARCHAR")
            print("  ✓ Added source_url column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  source_url column already exists")
            else:
                print(f"  ❌ Error adding source_url: {e}")

        try:
            db.conn.execute("ALTER TABLE main.events ADD COLUMN source_name VARCHAR")
            print("  ✓ Added source_name column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  source_name column already exists")
            else:
                print(f"  ❌ Error adding source_name: {e}")

        try:
            db.conn.execute("ALTER TABLE main.events ADD COLUMN user_email VARCHAR")
            print("  ✓ Added user_email column")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("  ⚠️  user_email column already exists")
            else:
                print(f"  ❌ Error adding user_email: {e}")

        # Create new source_scores table with source_url as key
        print("\n🔑 Migrating source_scores table...")
        print("  ⚠️  Note: Creating new table with source_url as primary key")
        print("  ⚠️  Old source_scores data will be preserved in source_scores_old")

        try:
            # Rename old table
            db.conn.execute("ALTER TABLE main.source_scores RENAME TO source_scores_old")
            print("  ✓ Renamed old source_scores to source_scores_old")
        except Exception as e:
            print(f"  ℹ️  Could not rename (table may not exist or already renamed): {e}")

        try:
            # Create new table
            db.conn.execute("""
                CREATE TABLE IF NOT EXISTS main.source_scores (
                    source_url VARCHAR PRIMARY KEY,
                    source_name VARCHAR,
                    thumbs_up_count INTEGER DEFAULT 0,
                    thumbs_down_count INTEGER DEFAULT 0,
                    score DECIMAL DEFAULT 0.0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("  ✓ Created new source_scores table with source_url key")
        except Exception as e:
            print(f"  ❌ Error creating new source_scores: {e}")

        print("\n✨ Migration Complete!")
        print("=" * 60)
        print("\n📝 Summary:")
        print("  - newsletters: Added html_content, send_status, created_at")
        print("  - events: Added snippet_title, source_url, source_name, user_email")
        print("  - source_scores: Recreated with source_url as primary key")
        print("\n⚠️  Note: Old source_scores data is in source_scores_old")
        print("     You can manually migrate it if needed.")

        db.close()
        return True

    except Exception as e:
        print(f"\n❌ Migration failed: {str(e)}")
        db.close()
        return False


if __name__ == "__main__":
    migrate_schema()
