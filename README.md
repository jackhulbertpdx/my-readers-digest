# My Readers Digest - Automated Weekly Newsletter

A customizable, feedback-driven content curation system that delivers a weekly digest of interesting, conversation-worthy snippets from across the web. Curate your own personalized newsletter based on your interests!

## 🎯 What It Does

This system automatically:
- **Fetches content** from customizable RSS feeds across multiple categories
- **Curates snippets** following your specific guidelines and preferences
- **Learns your preferences** via thumbs up/down feedback on each snippet
- **Prioritizes sources** based on your feedback scores
- **Sends weekly emails** on your chosen schedule in polished HTML format
- **Stores everything** in MotherDuck cloud database for analytics

## 📊 Example Categories

The system comes with sample RSS feeds, but you can customize to any topics:

1. **Arts & Design**: The Pudding, Dezeen, It's Nice That, Kottke.org
2. **Technology**: The Verge, Platformer
3. **Local News**: Your local newspapers and blogs
4. **Politics & Society**: Jacobin, Current Affairs, Dissent Magazine
5. **Music**: Brooklyn Vegan, Pitchfork, Resident Advisor, Bandcamp Daily
6. **Food & Cooking**: Serious Eats, Eater, culinary blogs

**Customize it!** Edit `src/fetch_content.py` to add your own RSS feeds and categories.

## 🏗️ Architecture

```
┌─────────────────┐
│  RSS Feeds      │
│  (20+ sources)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ fetch_content.py│ ← Fetches with smart prioritization
│  (feedparser)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ curate_digest.py│ ← Manual curation (or AI-assisted)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│generate_digest  │ ← Jinja2 HTML template
│     (.py)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│  HTML Digest    │────▶│ Email (SMTP) │
│  + Feedback API │     └──────────────┘
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  MotherDuck DB  │ ← Cloud analytics
│  (newsletters,  │
│   events, scores)│
└─────────────────┘
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file:

```bash
# Email Configuration
EMAIL_FROM=your-email@gmail.com
EMAIL_TO=recipient@gmail.com
EMAIL_PASSWORD=your-gmail-app-password

# Gmail SMTP Settings
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# MotherDuck Configuration
MOTHERDUCK_TOKEN=your-motherduck-token

# Feedback API Configuration
FEEDBACK_API_URL=http://localhost:5001
SECRET_KEY=your-secret-key-change-in-production
```

**Get Gmail App Password:**
1. Go to [Google Account Settings](https://myaccount.google.com/)
2. Security → 2-Step Verification → App passwords
3. Generate password for "Mail"

**Get MotherDuck Token:**
1. Sign up at [motherduck.com](https://motherduck.com)
2. Go to Settings → Access Tokens
3. Create new token

### 3. Customize for Your Interests

**This is the most important step!** The system comes with example content, but you need to personalize it:

**Edit `claude.md` (Curation Guidelines):**
- Replace example interests with YOUR specific interests
- Explain WHY each topic matters to you (not just what you like)
- Update the RSS source list with feeds you actually want to read
- Follow the customization instructions at the top of the file

**Edit `src/fetch_content.py` (RSS Feeds):**
- Update the `RSS_SOURCES` dictionary with your chosen feeds
- Organize them into categories that match your interests
- Test that your feeds work: `python3 src/fetch_content.py`

**Optional: Customize Email Template:**
- Edit `templates/digest_template.html` for different colors/fonts
- Modify the newsletter title and subtitle

### 4. Initialize Database

```bash
python3 src/database.py
```

### 5. Start Feedback API

```bash
python3 src/feedback_api.py
```

Runs on `http://localhost:5001`

### 6. Fetch Content & Generate Digest

**Option A: Manual Curation (Current)**
```bash
# Fetch RSS feeds (173 articles from last 7 days)
python3 src/fetch_content.py

# Create digest with curated real content
python3 src/curate_real_digest.py

# Send via email
python3 src/send_email.py output/digest_20251116.html
```

**Option B: Sample Content (Testing)**
```bash
python3 src/curate_digest.py
```

## 📧 Email Sending

```bash
python3 src/send_email.py output/digest_YYYYMMDD.html
```

---

## 🎨 Customization Guide

### Adding Your Own RSS Feeds

Edit `src/fetch_content.py` and update the `RSS_SOURCES` dictionary:

```python
RSS_SOURCES = {
    "your_category": [
        {
            "name": "Source Name",
            "url": "https://example.com/feed.xml",
            "category": "your_category"
        },
    ]
}
```

### Defining Your Interests

The heart of personalization is in `claude.md`. Replace the example interests with your own:

1. **Be specific:** Not just "I like art" but "I care about data visualization that reveals social patterns"
2. **Explain WHY:** Connect interests to your values, work, or curiosity
3. **Name examples:** Reference specific artists, thinkers, or works that resonate
4. **Show connections:** Explain how different interests relate to each other

### Customizing Email Design

Edit `templates/digest_template.html`:
- Change color scheme (search for hex codes like `#9d7c5a`)
- Update fonts in the `<style>` section
- Modify the header text and imagery
- Adjust spacing and layout

---

## 🎛️ Feedback System

### How It Works

1. Each snippet has 👍 and 👎 buttons in the HTML email
2. Clicks send events to Flask API (`/feedback` endpoint)
3. Database records events and updates scores
4. Future content fetches prioritize high-scoring sources

### Scoring Formula

Uses Bayesian averaging to prevent early bias:

```python
score = thumbs_up / (thumbs_up + thumbs_down + 2)
```

- Starts neutral at 0.5
- Requires multiple votes to move significantly
- Prevents single vote from dominating

### API Endpoints

- `GET /health` - Health check
- `POST /feedback` - Record feedback event
- `GET /scores/sources` - Get source scores
- `GET /scores/topics` - Get topic scores
- `GET /stats` - Overall statistics

### Check Stats

```bash
curl http://localhost:5001/stats | python3 -m json.tool
```

## 🗄️ Database Schema

**MotherDuck (Cloud DuckDB)**

Database name: `my_readers_digest`

### Tables

#### `newsletters`
```sql
CREATE TABLE newsletters (
    newsletter_id VARCHAR PRIMARY KEY,
    created_at TIMESTAMP,
    title VARCHAR,
    topics VARCHAR[]
)
```

#### `events`
```sql
CREATE TABLE events (
    event_id VARCHAR PRIMARY KEY,
    newsletter_id VARCHAR,
    snippet_id VARCHAR,
    event_type VARCHAR,  -- 'thumbs_up' or 'thumbs_down'
    source_name VARCHAR,
    topic VARCHAR,
    timestamp TIMESTAMP
)
```

#### `source_scores`
```sql
CREATE TABLE source_scores (
    source_name VARCHAR PRIMARY KEY,
    thumbs_up INTEGER,
    thumbs_down INTEGER,
    score FLOAT,
    last_updated TIMESTAMP
)
```

#### `topic_scores`
```sql
CREATE TABLE topic_scores (
    topic VARCHAR PRIMARY KEY,
    thumbs_up INTEGER,
    thumbs_down INTEGER,
    score FLOAT,
    last_updated TIMESTAMP
)
```

## 📂 Project Structure

```
my-readers-digest/
├── src/
│   ├── database.py           # MotherDuck connection & schema
│   ├── feedback_api.py       # Flask REST API for feedback
│   ├── fetch_content.py      # RSS feed fetcher with prioritization
│   ├── curate_digest.py      # Sample curated content
│   ├── curate_real_digest.py # Real November 2025 content
│   ├── generate_digest.py    # HTML generation + DB storage
│   └── send_email.py         # SMTP email sender
├── templates/
│   └── digest_template.html  # Jinja2 template with feedback buttons
├── output/
│   └── digest_*.html         # Generated digests
├── data/
│   └── raw_content/          # Fetched RSS content (JSON)
├── requirements.txt
├── .env                      # Environment variables (DO NOT COMMIT)
├── CLAUDE.md                # Curation guidelines
└── README.md
```

## 🤖 Automation

### Weekly Schedule (GitHub Actions)

Create `.github/workflows/weekly-digest.yml`:

```yaml
name: Weekly Digest

on:
  schedule:
    - cron: '0 14 * * 1'  # Every Monday at 9am EST (14:00 UTC)
  workflow_dispatch:       # Manual trigger

jobs:
  generate-and-send:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Fetch content
        run: python3 src/fetch_content.py

      - name: Generate digest
        run: python3 src/curate_real_digest.py

      - name: Send email
        run: python3 src/send_email.py output/digest_*.html
        env:
          EMAIL_FROM: ${{ secrets.EMAIL_FROM }}
          EMAIL_TO: ${{ secrets.EMAIL_TO }}
          EMAIL_PASSWORD: ${{ secrets.EMAIL_PASSWORD }}
          MOTHERDUCK_TOKEN: ${{ secrets.MOTHERDUCK_TOKEN }}
```

### Required GitHub Secrets

Add these in repo Settings → Secrets:
- `EMAIL_FROM`
- `EMAIL_TO`
- `EMAIL_PASSWORD` (Gmail App Password)
- `MOTHERDUCK_TOKEN`

## 🛠️ Development

### Test Digest Generation

```bash
python3 src/curate_digest.py
open output/digest_*.html
```

### Test Feedback API

```bash
# Terminal 1: Start API
python3 src/feedback_api.py

# Terminal 2: Test endpoint
curl -X POST http://localhost:5001/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "newsletter_id": "test_123",
    "snippet_id": "snippet_1",
    "event_type": "thumbs_up",
    "source_name": "The Pudding",
    "topic": "visual_arts"
  }'
```

### Check Database

```python
from src.database import DigestDatabase

db = DigestDatabase()
db.connect()

# Get source scores
scores = db.get_source_scores()
print(scores)

# Get topic scores
topics = db.get_topic_scores()
print(topics)

db.close()
```

## 📈 Analytics Queries

**Top performing sources:**
```sql
SELECT source_name, score, thumbs_up, thumbs_down
FROM source_scores
ORDER BY score DESC
LIMIT 10;
```

**Engagement over time:**
```sql
SELECT DATE_TRUNC('week', timestamp) as week,
       COUNT(*) as total_feedback,
       SUM(CASE WHEN event_type = 'thumbs_up' THEN 1 ELSE 0 END) as positive
FROM events
GROUP BY week
ORDER BY week DESC;
```

**Best performing topics:**
```sql
SELECT topic, score, thumbs_up, thumbs_down
FROM topic_scores
ORDER BY score DESC;
```

## 🔧 Troubleshooting

### RSS Feeds Returning 0 Articles

Some feeds may be blocked or have changed URLs. Current working sources:
- ✅ Dezeen (50 articles)
- ✅ The Verge (10 articles)
- ✅ Mission Local (29 articles)
- ✅ Jacobin (20 articles)
- ✅ Pitchfork (30 articles)

Update URLs in `src/fetch_content.py` if feeds return 404.

### Port 5000 Already in Use (macOS AirPlay)

The API uses port 5001 by default to avoid conflicts. If still issues:
```bash
# Disable AirPlay Receiver in System Preferences
# OR change port in .env
FEEDBACK_API_URL=http://localhost:5002
```

### MotherDuck Connection Issues

Ensure token is valid and database exists:
```python
# Database auto-creates on first connect
db = DigestDatabase()
db.connect()  # Creates 'jacks_digest' if needed
```

### Email Not Sending

1. Verify Gmail App Password (not regular password)
2. Check 2FA is enabled on Google Account
3. Test with simple script:
   ```python
   import smtplib
   from email.mime.text import MIMEText

   # Your test code here
   ```

## 🎨 Customization

### Change Curation Guidelines

Edit `CLAUDE.md` with your preferences:
- Tone (enthusiastic, academic, casual)
- Content preferences (specific artists, topics, styles)
- Snippet format (length, structure)

### Add New RSS Sources

Edit `src/fetch_content.py`:

```python
RSS_SOURCES = {
    "your_category": [
        {
            "name": "Source Name",
            "url": "https://example.com/feed",
            "category": "your_category"
        },
    ]
}
```

### Modify Email Template

Edit `templates/digest_template.html`:
- Change colors, fonts, layout
- Add/remove sections
- Customize feedback buttons

## 📝 Curation Philosophy

From `CLAUDE.md`:

**What Makes a Good Snippet:**
- Surprising, counterintuitive, or makes you go "huh, I never thought about it that way"
- Has a narrative or story element (not just facts)
- Specific and concrete (not abstract trends)
- Makes the reader sound smart without being pretentious
- Naturally leads to conversation

**What to AVOID:**
- Breaking news that will be stale by tomorrow
- Obvious things everyone already knows
- Dry statistics without a story
- Corporate announcements (unless genuinely fascinating)
- Political hot takes (unless transcending politics)
- Anything depressing or anxiety-inducing

## 🔮 Future Enhancements

- [ ] AI-assisted curation using Claude API
- [ ] Web interface for manual snippet selection
- [ ] More sophisticated prioritization (time decay, diversity)
- [ ] Multi-recipient support with personalized preferences
- [ ] Mobile app for easier feedback
- [ ] A/B testing different snippet formats
- [ ] Integration with read-it-later services
- [ ] Audio version (podcast feed)

## 📜 License

Personal project - feel free to adapt for your own use.

## 🤝 Contributing

This is a personal digest system, but suggestions welcome!

## 📧 Contact

Questions? Open an issue on GitHub or fork this project to customize it for your own digest!

---

**Built with:** Python, Flask, DuckDB/MotherDuck, feedparser, Jinja2, Gmail SMTP

**Last updated:** November 16, 2025
