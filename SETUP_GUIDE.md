# 🚀 Complete Setup Guide - Jack of All Trades Digest

## Overview

You now have a **fully automated, feedback-driven content curation system** with:

✅ **Smart Content Fetching** - Pulls from 20+ RSS feeds
✅ **MotherDuck Database** - Stores all newsletters and feedback
✅ **Interactive Feedback** - Thumbs up/down on each snippet
✅ **Machine Learning** - Prioritizes sources you like
✅ **Email Delivery** - Beautiful HTML emails
✅ **Local Preview** - Test before sending

---

## 📋 Prerequisites

1. **Python 3.8+** installed
2. **MotherDuck Account** (free tier available)
3. **Gmail Account** (for sending emails)

---

## 🔧 Step 1: Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install all dependencies
pip install -r requirements.txt
```

---

## 🗄️ Step 2: Set Up MotherDuck

### Create MotherDuck Account

1. Go to [https://motherduck.com](https://motherduck.com)
2. Sign up for a free account
3. Get your access token from the MotherDuck dashboard

### Get Your Token

```bash
# After signing up, get your token from:
# Settings → Access Tokens → Create New Token
```

---

## ⚙️ Step 3: Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Email Configuration
EMAIL_FROM=your-email@gmail.com
EMAIL_TO=your-recipient@gmail.com
EMAIL_PASSWORD=your-gmail-app-password

# Gmail SMTP
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# MotherDuck
MOTHERDUCK_TOKEN=your-motherduck-token-here

# Feedback API
FEEDBACK_API_URL=http://localhost:5000
SECRET_KEY=your-random-secret-key-here
```

### Gmail App Password

1. Go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Generate an App Password
3. Use this password (not your regular Gmail password)

---

## 🗃️ Step 4: Initialize Database

```bash
# Test database connection and create schema
python src/database.py
```

You should see:
```
✓ Connected to database
✓ Database schema initialized
✨ Database is ready!
```

---

## 🎯 Step 5: Test the System

### A. Generate Sample Digest

```bash
python src/generate_digest.py
```

This creates a sample digest with interactive feedback buttons.

### B. Start Feedback API

Open a **new terminal window** and run:

```bash
python src/feedback_api.py
```

You should see:
```
🚀 Starting Feedback API Server
API running at: http://localhost:5000
```

### C. Test Feedback

1. Open the generated digest in your browser:
   ```bash
   open output/digest_20241118.html
   ```

2. Click a 👍 or 👎 button

3. You should see a confirmation message!

### D. Check Scores

```bash
# View source scores
curl http://localhost:5000/scores/sources

# View stats
curl http://localhost:5000/stats
```

---

## 🔄 Complete Workflow

### Option 1: Interactive Menu

```bash
python main.py
```

Select from the menu:
1. Fetch RSS content
2. Generate digest
3. Start feedback API
4. Send email

### Option 2: Manual Steps

```bash
# 1. Start feedback API (keep running)
python src/feedback_api.py &

# 2. Fetch latest content
python src/fetch_content.py

# 3. Generate digest (uses sample data for now)
python src/generate_digest.py

# 4. Preview digest
open output/digest_*.html

# 5. Send email
python src/send_email.py output/digest_20241118.html
```

---

## 📊 How the Feedback Loop Works

### 1. **User Clicks Thumbs Up/Down**
   - JavaScript sends feedback to API
   - Button highlights green (up) or red (down)
   - Toast notification confirms

### 2. **API Stores Feedback**
   - Records event in `events` table
   - Updates score in `source_scores` table
   - Updates score in `topic_scores` table

### 3. **Scoring Formula**
   ```
   score = thumbs_up / (thumbs_up + thumbs_down + 2)
   ```
   - Ranges from 0.0 to 1.0
   - New sources start at 0.5 (neutral)
   - More feedback = more accurate score

### 4. **Prioritization**
   - Next time you fetch content, high-scoring sources are fetched first
   - Low-scoring sources deprioritized but not removed
   - System learns your preferences over time

---

## 🎨 Customization

### Add New RSS Sources

Edit `src/fetch_content.py`:

```python
RSS_SOURCES = {
    "your_category": [
        {
            "name": "Your Source",
            "url": "https://example.com/feed.xml",
            "category": "your_category"
        },
    ],
}
```

### Modify HTML Template

Edit `templates/digest_template.html` to change:
- Colors
- Fonts
- Layout
- Button styles

### Adjust Scoring Algorithm

Edit `src/database.py` in the `_update_source_score` method to change how scores are calculated.

---

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Test connection
python src/database.py

# Check token in .env file
# Make sure MOTHERDUCK_TOKEN is set correctly
```

### Feedback Buttons Not Working

1. **Check API is running:**
   ```bash
   curl http://localhost:5000/health
   ```

2. **Check browser console for errors:**
   - Open digest in browser
   - Press F12 → Console tab
   - Look for error messages

3. **CORS issues:**
   - Make sure Flask-CORS is installed
   - API should allow localhost connections

### Email Not Sending

```bash
# Test email config
python src/send_email.py

# Make sure you're using Gmail App Password
# NOT your regular Gmail password
```

---

## 📈 Next Steps

### Week 1: Learn the System
- Generate sample digests
- Test feedback buttons
- Explore the database

### Week 2: Add Real Content
- Manually curate 2-3 snippets from fetched RSS content
- Create your first real digest
- Start collecting feedback

### Week 3: Automation
- Set up weekly cron job or GitHub Action
- Automate content fetching
- (Future) Add AI-assisted curation

---

## 🔐 Security Notes

1. **Never commit .env file** - It's in .gitignore
2. **Keep tokens secret** - Don't share your MotherDuck token
3. **Use App Passwords** - Never use real Gmail password
4. **Secure API** - For production, add authentication

---

## 💡 Pro Tips

1. **Give feedback consistently** - The more you rate, the smarter it gets
2. **Don't worry about thumbs down** - Sources stay in rotation even if deprioritized
3. **Check stats regularly** - `curl http://localhost:5000/stats` shows your preferences
4. **Start small** - Don't try to curate all 7 categories at once

---

## 🆘 Getting Help

### Check the Logs
```bash
# API logs
python src/feedback_api.py

# Database logs
python src/database.py
```

### View Database Tables
```bash
python -c "
from src.database import DigestDatabase
db = DigestDatabase()
db.connect()
scores = db.get_source_scores()
for s in scores:
    print(f\"{s['source_name']}: {s['score']:.2f}\")
"
```

---

## ✨ You're All Set!

The system is ready to use. Start by:

1. ✅ Running `python src/generate_digest.py`
2. ✅ Starting feedback API: `python src/feedback_api.py`
3. ✅ Opening digest and clicking feedback buttons
4. ✅ Watching your preferences shape future content!

**Happy curating! 🚀**
