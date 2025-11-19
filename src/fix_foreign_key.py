"""
Fix Foreign Key Constraint Issue
Recreates events table without foreign key constraint.
"""

from database import DigestDatabase
from dotenv import load_dotenv

load_dotenv()

def fix_foreign_key():
    """Remove foreign key constraint from events table."""
    print("\n🔧 Fixing Foreign Key Constraint\n")
    print("=" * 60)

    db = DigestDatabase()
    if not db.connect():
        print("❌ Could not connect to database")
        return False

    try:
        # Backup existing events
        print("📦 Backing up existing events...")
        db.conn.execute("CREATE TABLE IF NOT EXISTS main.events_backup AS SELECT * FROM main.events")
        print("  ✓ Created events_backup")

        # Drop old events table
        print("\n🗑️  Dropping old events table...")
        db.conn.execute("DROP TABLE main.events")
        print("  ✓ Dropped events table")

        # Recreate without foreign key
        print("\n📝 Creating new events table (without foreign key)...")
        db.conn.execute("""
            CREATE TABLE main.events (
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
        print("  ✓ Created new events table")

        # Restore data
        print("\n♻️  Restoring event data...")
        db.conn.execute("""
            INSERT INTO main.events
            SELECT * FROM main.events_backup
        """)
        count = db.conn.execute("SELECT COUNT(*) FROM main.events").fetchone()[0]
        print(f"  ✓ Restored {count} events")

        print("\n✨ Fix Complete!")
        print("=" * 60)

        db.close()
        return True

    except Exception as e:
        print(f"\n❌ Fix failed: {str(e)}")
        db.close()
        return False


if __name__ == "__main__":
    fix_foreign_key()
