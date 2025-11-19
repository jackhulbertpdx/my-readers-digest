# ✨ Jack of All Trades - Complete System Overview

## 🎉 What We Built

A **fully-functional, feedback-driven content curation system** that learns your preferences and gets smarter over time!

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Weekly Workflow                      │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  1. CONTENT FETCHING (fetch_content.py)                 │
│     • Fetches RSS feeds from 20+ sources                │
│     • Prioritizes based on feedback scores              │
│     • Stores raw content in data/raw_content/           │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  2. MANUAL CURATION (You)                               │
│     • Review fetched content                            │
│     • Select interesting snippets                       │
│     • Follow guidelines in CLAUDE.md                    │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  3. DIGEST GENERATION (generate_digest.py)              │
│     • Creates beautiful HTML newsletter                 │
│     • Adds unique IDs to each snippet                   │
│     • Stores newsletter in MotherDuck database          │
│     • Saves HTML to output/                             │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  4. LOCAL PREVIEW                                       │
│     • Open HTML file in browser                         │
│     • Review content and formatting                     │
│     • Test feedback buttons locally                     │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  5. EMAIL DELIVERY (send_email.py)                      │
│     • Sends via Gmail SMTP                              │
│     • Beautiful HTML formatting                         │
│     • Interactive feedback buttons included             │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  6. FEEDBACK COLLECTION (feedback_api.py)               │
│     • Flask API server receives clicks                  │
│     • Stores events in MotherDuck                       │
│     • Updates source and topic scores                   │
│     • Learning loop completes! 🔄                       │
└─────────────────────────────────────────────────────────┘
```

---

## 📦 Components

### 1. **Content Fetcher** (`src/fetch_content.py`)

**What it does:**
- Fetches RSS feeds from 20+ sources across 7 categories
- Prioritizes sources based on your feedback scores
- Stores raw content for manual curation

**Key Features:**
- ✅ Smart prioritization (learns from feedback)
- ✅ Rate limiting (polite to servers)
- ✅ Error handling (graceful failures)
- ✅ Configurable lookback period

**Usage:**
```bash
python src/fetch_content.py
```

### 2. **Database System** (`src/database.py`)

**What it does:**
- Manages MotherDuck/DuckDB connection
- Stores newsletters, events, and scores
- Handles feedback scoring logic

**Database Schema:**

```sql
-- Newsletters table
newsletters (
    id VARCHAR PRIMARY KEY,
    timestamp TIMESTAMP,
    title VARCHAR,
    topics JSON,
    sent BOOLEAN,
    sent_at TIMESTAMP
)

-- Events table (feedback)
events (
    id VARCHAR PRIMARY KEY,
    newsletter_id VARCHAR,
    snippet_id VARCHAR,
    event_type VARCHAR,  -- 'thumbs_up' or 'thumbs_down'
    event_data JSON,
    timestamp TIMESTAMP
)

-- Source scores
source_scores (
    source_name VARCHAR PRIMARY KEY,
    total_thumbs_up INTEGER,
    total_thumbs_down INTEGER,
    score DECIMAL,  -- 0.0 to 1.0
    last_updated TIMESTAMP
)

-- Topic scores
topic_scores (
    topic VARCHAR PRIMARY KEY,
    total_thumbs_up INTEGER,
    total_thumbs_down INTEGER,
    score DECIMAL,
    last_updated TIMESTAMP
)
```

**Usage:**
```bash
python src/database.py  # Test connection
```

### 3. **Digest Generator** (`src/generate_digest.py`)

**What it does:**
- Takes curated snippets (JSON format)
- Generates beautiful HTML newsletter
- Adds unique IDs for feedback tracking
- Stores newsletter in database

**Key Features:**
- ✅ Jinja2 templating
- ✅ Responsive design
- ✅ Interactive feedback buttons
- ✅ Auto-saves to database

**Usage:**
```bash
python src/generate_digest.py  # Creates sample
```

### 4. **Feedback API** (`src/feedback_api.py`)

**What it does:**
- Flask REST API for handling feedback clicks
- Records events in database
- Updates source and topic scores
- Provides analytics endpoints

**Endpoints:**

```
GET  /health              - Health check
POST /feedback            - Record thumbs up/down
GET  /scores/sources      - Get source scores
GET  /scores/topics       - Get topic scores
GET  /stats               - Get overall statistics
```

**Usage:**
```bash
python src/feedback_api.py  # Starts server on :5000
```

### 5. **Email Sender** (`src/send_email.py`)

**What it does:**
- Sends HTML digest via Gmail SMTP
- Handles authentication securely
- Marks newsletters as sent in database

**Key Features:**
- ✅ Gmail SMTP support
- ✅ HTML email formatting
- ✅ Error handling
- ✅ Test mode

**Usage:**
```bash
python src/send_email.py output/digest_20241118.html
```

### 6. **HTML Template** (`templates/digest_template.html`)

**What it includes:**
- Beautiful gradient header
- Responsive design
- Interactive feedback buttons (👍/👎)
- JavaScript for API communication
- LocalStorage for state persistence
- Toast notifications

**Key Features:**
- ✅ Mobile-responsive
- ✅ Accessible (ARIA labels)
- ✅ Smooth animations
- ✅ Offline-first (localStorage)

---

## 🔄 The Feedback Loop Explained

### Step 1: User Clicks Thumbs Up/Down

```javascript
// In the email/browser
User clicks 👍 on "99% Invisible" snippet
  ↓
JavaScript sends POST to /feedback
  ↓
{
  "newsletter_id": "newsletter_20241118",
  "snippet_id": "snippet_1",
  "event_type": "thumbs_up",
  "source_name": "99% Invisible",
  "topic": "Visual Arts & Interiors"
}
```

### Step 2: API Records Feedback

```python
# feedback_api.py receives the click
def record_feedback():
    # Store event
    db.record_feedback_event(...)

    # Update source score
    db._update_source_score("99% Invisible", "thumbs_up")

    # Update topic score
    db._update_topic_score("Visual Arts & Interiors", "thumbs_up")
```

### Step 3: Database Updates Scores

```python
# Scoring formula (simplified Bayesian average)
score = thumbs_up / (thumbs_up + thumbs_down + 2)

# Example:
# Before: 0 up, 0 down → score = 0/2 = 0.00
# After 1 up: 1 up, 0 down → score = 1/3 = 0.33
# After 2 up: 2 up, 0 down → score = 2/4 = 0.50
# After 3 up: 3 up, 0 down → score = 3/5 = 0.60
# ...and so on!
```

### Step 4: Next Fetch Uses Scores

```python
# fetch_content.py prioritizes sources
def fetch_all_feeds():
    scores = get_source_prioritization()
    # scores = {"99% Invisible": 0.75, "The Verge": 0.45, ...}

    # Sort sources by score (high to low)
    sources = prioritize_sources(sources, scores)

    # Fetch in priority order
    # High-scoring sources fetched first!
```

### Result: System Learns Your Preferences! 🎓

```
Week 1: All sources equal priority
  ↓
You give thumbs up to design/art sources
You give thumbs down to generic tech news
  ↓
Week 2: Design sources prioritized
Tech sources deprioritized (but still fetched)
  ↓
System gets more content you like!
```

---

## 📊 Data Flow

### Content Fetching Flow
```
RSS Feeds → fetch_content.py → raw_content/*.json → Manual Curation
```

### Digest Generation Flow
```
Curated Snippets → generate_digest.py → MotherDuck → HTML File
```

### Feedback Flow
```
User Click → JavaScript → Flask API → MotherDuck → Updated Scores
```

### Prioritization Flow
```
MotherDuck Scores → fetch_content.py → Prioritized Fetching
```

---

## 🎯 Key Features

### ✅ Fully Implemented

1. **Smart Content Fetching**
   - 20+ RSS sources configured
   - Automatic prioritization
   - Graceful error handling

2. **MotherDuck Integration**
   - All data persisted
   - Full schema implemented
   - Local DuckDB fallback

3. **Interactive Feedback**
   - Thumbs up/down buttons
   - Real-time API calls
   - Visual confirmation

4. **Scoring System**
   - Bayesian average formula
   - Source-level scores
   - Topic-level scores

5. **Beautiful HTML**
   - Responsive design
   - Smooth animations
   - Professional styling

6. **Email Delivery**
   - Gmail SMTP
   - HTML formatting
   - Secure authentication

---

## 🚧 Current Limitations

### Manual Steps Required

1. **Content Curation**
   - You still need to manually review fetched content
   - Select interesting snippets
   - Write up in the required format

2. **Snippet Creation**
   - No AI-assisted curation yet
   - You write the "Story," "Why it Matters," etc.

3. **Scheduling**
   - No automatic weekly runs
   - You trigger manually

### Future Enhancements (Phase 2)

1. **AI-Assisted Curation**
   - Use Claude API to help identify interesting snippets
   - Auto-generate conversation starters
   - Suggest snippet categorization

2. **Automated Scheduling**
   - GitHub Actions for weekly runs
   - Automatic email sending
   - Cron job integration

3. **Web Dashboard**
   - Visual interface for feedback stats
   - Content management UI
   - Source configuration panel

---

## 💾 Data Storage

### Local Files

```
data/
  raw_content/
    rss_content_20241118_120000.json  # Fetched RSS content
    transcripts_20241118_120000.json   # Podcast transcripts

output/
  digest_20241118.html                 # Generated digests

local.duckdb                          # Local database (if no MotherDuck)
```

### MotherDuck Cloud

```
jacks_digest (database)
  main (schema)
    newsletters       # All generated newsletters
    events            # All feedback clicks
    source_scores     # Source performance
    topic_scores      # Topic performance
```

---

## 🔐 Security

### Handled Securely

✅ Environment variables (.env) not committed
✅ Gmail App Passwords (not real passwords)
✅ MotherDuck tokens encrypted
✅ API runs locally (not exposed to internet)

### For Production

⚠️ Add API authentication
⚠️ Use HTTPS for public deployment
⚠️ Rotate secrets regularly
⚠️ Monitor API usage

---

## 🎓 Learning the System

### Week 1: Basics
- Generate sample digests
- Test feedback buttons
- Explore database

### Week 2: Real Usage
- Fetch real RSS content
- Manually curate 2-3 snippets
- Send your first real digest
- Start collecting feedback

### Week 3: Optimization
- Review feedback stats
- Adjust source priorities
- Fine-tune categories

### Week 4+: Advanced
- Add custom RSS sources
- Customize HTML template
- Set up automation

---

## 📈 Success Metrics

Track these over time:

1. **Feedback Rate**
   - % of snippets that get feedback
   - Target: 50%+ feedback rate

2. **Source Quality**
   - Average score by source
   - Identify top performers

3. **Topic Preferences**
   - Which categories you prefer
   - Adjust future curation

4. **Read Time**
   - Time to digest (aim for 3 min)

---

## 🎨 Customization Guide

### Add New Sources

1. Edit `src/fetch_content.py`
2. Add to `RSS_SOURCES` dict
3. Test with `python src/fetch_content.py`

### Change Colors

1. Edit `templates/digest_template.html`
2. Modify CSS color values
3. Regenerate digest to see changes

### Adjust Scoring

1. Edit `src/database.py`
2. Modify `_update_source_score` method
3. Test with sample feedback

### Custom Categories

1. Update `RSS_SOURCES` in `fetch_content.py`
2. Update `CLAUDE.md` with new guidelines
3. Adjust HTML template sections

---

## 🚀 You're Ready!

You now have:

✅ Complete feedback-driven system
✅ MotherDuck database integration
✅ Smart content prioritization
✅ Beautiful HTML newsletters
✅ Full documentation

**Next steps:**
1. Read `SETUP_GUIDE.md` for detailed setup
2. Generate your first digest
3. Test the feedback system
4. Start curating!

**Let the system learn your preferences! 🎓✨**
