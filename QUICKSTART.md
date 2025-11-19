# 🚀 Quick Start Guide

## First Time Setup (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

✅ **Done!** You just installed this.

### 2. Test the System

Generate a sample digest to see how it looks:

```bash
python3 src/generate_digest.py
```

This creates a sample digest in `output/digest_YYYYMMDD.html`.

Open it in your browser to see the beautiful format!

### 3. Set Up Email (Optional)

**Only needed if you want to send emails automatically.**

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your info:
   ```
   EMAIL_FROM=your-email@gmail.com
   EMAIL_TO=your-recipient@gmail.com
   EMAIL_PASSWORD=your-app-password
   ```

3. **For Gmail:**
   - Go to: https://myaccount.google.com/apppasswords
   - Generate an App Password
   - Use that password (not your regular Gmail password)

4. Test it:
   ```bash
   python3 src/send_email.py output/digest_20251116.html
   ```

## Weekly Workflow

### Option A: Interactive (Easiest)

```bash
python3 main.py
```

Then select option 7 (Full workflow) to:
1. Fetch RSS content
2. Generate sample digest
3. Preview in browser

### Option B: Manual Steps

```bash
# 1. Fetch latest content
python3 src/fetch_content.py

# 2. (Optional) Add YouTube transcripts
# First create video_urls.txt with YouTube links, then:
python3 src/fetch_transcripts.py

# 3. Generate digest (currently uses sample data)
python3 src/generate_digest.py

# 4. Preview
open output/digest_*.html  # Mac
# xdg-open output/digest_*.html  # Linux
# start output/digest_*.html  # Windows

# 5. Send via email
python3 src/send_email.py output/digest_20251116.html
```

## Current Workflow Status

### ✅ What's Working Now:
- RSS feed fetching from 20+ sources
- YouTube transcript fetching
- Beautiful HTML email template
- Email sending via Gmail
- Local preview
- Interactive CLI

### 🚧 What's Manual (For Now):
- **Curation**: You need to manually review fetched content and create snippets
- **Scheduling**: You run it when you want to create a digest

### 🔮 Future Enhancements:
- AI-assisted curation (Claude helps pick interesting snippets)
- Automatic weekly scheduling
- Web dashboard

## Next Steps

### This Week:
1. Run the sample digest to see the format
2. Set up email if you want
3. Try fetching real RSS content

### Next Week:
1. Manually curate 2-3 snippets from fetched content
2. Create a custom digest (we can build this together)
3. Send your first real digest!

## Tips

- **Start small**: Don't try to do all 7 categories at once
- **Use the sample**: The sample digest shows exactly what format to aim for
- **RSS is easier**: Start with RSS feeds before tackling YouTube transcripts
- **Preview first**: Always preview before sending

## Getting Help

- Check `README.md` for detailed documentation
- Check `CLAUDE.md` for curation guidelines
- Run `python3 main.py` and explore the interactive menu

---

Made with ✨ for staying interesting!
