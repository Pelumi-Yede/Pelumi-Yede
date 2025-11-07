# 💰 Automated Grant Finder for Vizible Africa

A fully automated system that searches the entire internet for grant opportunities, filters them based on specific eligibility criteria, and sends weekly email digests every Friday.

## 🎯 Overview

This system is designed for **Vizible Africa**, a media publication focused on the African tech ecosystem, to automatically discover relevant grant opportunities without any manual effort.

### What It Does

1. **Searches the entire web** for grants using 20+ targeted queries
2. **Scrapes known grant sources** directly (Google News Initiative, Knight Foundation, etc.)
3. **Filters grants** based on Vizible Africa's unique eligibility:
   - Woman founder ✓
   - Canadian citizen ✓
   - Nigerian/African founder ✓
   - Media/journalism business ✓
   - Operating for/focused on Africa ✓
4. **Prevents duplicates** using persistent history tracking
5. **Sends weekly emails** every Friday at 9:00 AM EST
6. **Requires zero manual work** after initial setup

## ✨ Features

- **Comprehensive Search**: Uses multiple methods (web search, direct scraping, APIs)
- **Smart Filtering**: AI-powered relevance scoring and eligibility matching
- **Duplicate Prevention**: Never sends the same grant twice
- **Professional Emails**: Beautiful HTML emails with all grant details
- **Automated Scheduling**: Runs every Friday via GitHub Actions
- **Deadline Tracking**: Never sends expired grants
- **Error Handling**: Graceful failure recovery and logging
- **Cost Effective**: Runs on free GitHub Actions tier

## 📋 Requirements

- Python 3.10 or higher
- GitHub account (for automated scheduling)
- Email service:
  - **Option A**: SendGrid account (free tier available) **[RECOMMENDED]**
  - **Option B**: Gmail with App Password
- Optional: Google Custom Search API (for enhanced results)

## 🚀 Quick Start Guide

### Step 1: Clone or Download

```bash
cd /path/to/your/projects
git clone <your-repo-url>
cd grant-finder
```

### Step 2: Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and fill in your credentials:

   ```bash
   # For SendGrid (recommended):
   SENDGRID_API_KEY=your_sendgrid_api_key_here
   EMAIL_METHOD=sendgrid

   # OR for Gmail:
   # GMAIL_USER=your_email@gmail.com
   # GMAIL_APP_PASSWORD=your_gmail_app_password
   # EMAIL_METHOD=gmail_smtp

   # Recipient
   RECIPIENT_EMAIL=pelumiyede@gmail.com

   # Optional: Search APIs for better results
   # GOOGLE_CUSTOM_SEARCH_API_KEY=your_google_api_key
   # GOOGLE_CUSTOM_SEARCH_ENGINE_ID=your_search_engine_id
   ```

### Step 4: Test the System

```bash
# Run the test suite
python test_grant_finder.py

# Run a dry-run (doesn't send email, just prints)
python main.py --dry-run

# Run in test mode (sends email but doesn't update history)
python main.py --test
```

### Step 5: Set Up GitHub Actions (For Automation)

1. Push your code to GitHub
2. Go to your repository **Settings → Secrets and variables → Actions**
3. Add the following secrets:

   | Secret Name | Value |
   |------------|-------|
   | `SENDGRID_API_KEY` | Your SendGrid API key |
   | `RECIPIENT_EMAIL` | pelumiyede@gmail.com |
   | `EMAIL_METHOD` | sendgrid |

4. Enable GitHub Actions:
   - Go to **Actions** tab
   - Enable workflows if prompted
   - The workflow will run automatically every Friday at 9 AM EST

### Step 6: Manual Trigger (Optional)

To test the workflow immediately:

1. Go to **Actions** tab in your GitHub repository
2. Click **Weekly Grant Finder** workflow
3. Click **Run workflow** button
4. Click green **Run workflow** button

## 📧 Email Configuration Options

### Option A: SendGrid (Recommended)

1. Sign up at [SendGrid](https://sendgrid.com/) (free tier: 100 emails/day)
2. Create an API key:
   - Go to Settings → API Keys
   - Create API Key with "Mail Send" permissions
   - Copy the key (you won't see it again!)
3. Add to `.env`:
   ```
   SENDGRID_API_KEY=SG.xxxxxxxxxxxxx
   EMAIL_METHOD=sendgrid
   ```

### Option B: Gmail SMTP

1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account → Security
   - Under "Signing in to Google", select "App passwords"
   - Generate password for "Mail" on "Other device"
3. Add to `.env`:
   ```
   GMAIL_USER=your_email@gmail.com
   GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
   EMAIL_METHOD=gmail_smtp
   ```

## 🔍 Google Custom Search Setup (Optional but Recommended)

For better search results:

1. Create a Google Custom Search Engine:
   - Go to [Google Custom Search](https://programmablesearchengine.google.com/)
   - Click "Add" to create new search engine
   - Set to search "Entire web"
   - Copy the Search Engine ID

2. Get Google API Key:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create new project or select existing
   - Enable "Custom Search API"
   - Create credentials → API Key
   - Copy the API key

3. Add to `.env`:
   ```
   GOOGLE_CUSTOM_SEARCH_API_KEY=your_api_key
   GOOGLE_CUSTOM_SEARCH_ENGINE_ID=your_engine_id
   ```

## 📁 Project Structure

```
grant-finder/
├── .github/
│   └── workflows/
│       └── grant_finder.yml       # GitHub Actions workflow
├── src/
│   ├── __init__.py
│   ├── config.py                  # Configuration management
│   ├── models.py                  # Data models (Grant, History)
│   ├── searcher.py                # Web search & scraping
│   ├── filter.py                  # Filtering & eligibility
│   ├── storage.py                 # History management
│   └── emailer.py                 # Email generation & sending
├── data/
│   └── grant_history.json         # Persistent grant history
├── tests/
│   └── test_grant_finder.py       # Test suite
├── main.py                        # Main entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
├── .gitignore
└── README.md                      # This file
```

## 🔧 Configuration

### Search Queries

The system uses 20+ search queries targeting different grant categories. You can modify these in `src/config.py`:

```python
SEARCH_QUERIES = [
    "grants for women founders media 2024 2025",
    "Canadian media startup grants",
    # ... add more queries
]
```

### Grant Sources

Known grant sources are scraped directly. Add more in `src/config.py`:

```python
GRANT_SOURCES = [
    {
        'name': 'Your Foundation',
        'url': 'https://example.com/grants',
        'type': 'media'
    },
    # ... add more sources
]
```

### Eligibility Keywords

Modify eligibility criteria in `src/config.py`:

```python
ELIGIBILITY_KEYWORDS = {
    'women': ['women', 'woman', 'female', ...],
    'canadian': ['canada', 'canadian', ...],
    # ... modify as needed
}
```

## 🧪 Testing

### Run Full Test Suite

```bash
python test_grant_finder.py
```

### Manual Testing

```bash
# Dry run (print email, don't send)
python main.py --dry-run

# Test mode (send email, don't update history)
python main.py --test

# Production run (send email, update history)
python main.py
```

## 🤖 GitHub Actions Workflow

The workflow runs automatically every Friday at 9 AM EST (14:00 UTC).

**Schedule**: `cron: '0 14 * * 5'`

### What It Does:

1. Checks out the code
2. Sets up Python environment
3. Installs dependencies
4. Runs the grant finder
5. Commits updated history back to the repository
6. Uploads logs if there's a failure

### Required GitHub Secrets:

| Secret | Description |
|--------|-------------|
| `SENDGRID_API_KEY` | SendGrid API key for sending emails |
| `RECIPIENT_EMAIL` | Email address to send grants to |
| `EMAIL_METHOD` | Email method: `sendgrid` or `gmail_smtp` |
| `GMAIL_USER` | (If using Gmail) Gmail address |
| `GMAIL_APP_PASSWORD` | (If using Gmail) Gmail app password |

### Optional Secrets:

| Secret | Description |
|--------|-------------|
| `GOOGLE_CUSTOM_SEARCH_API_KEY` | Google API key for enhanced search |
| `GOOGLE_CUSTOM_SEARCH_ENGINE_ID` | Google Custom Search engine ID |
| `OPENAI_API_KEY` | OpenAI API key for AI-enhanced filtering |

## 📊 Monitoring & Logs

### Execution History

Check `data/grant_history.json` for:
- All grants ever sent
- Execution logs (last 52 weeks)
- Statistics

### GitHub Actions Logs

View detailed execution logs:
1. Go to **Actions** tab in your repository
2. Click on the latest workflow run
3. Expand "Run Grant Finder" step to see full logs

### Email Delivery

- **SendGrid**: Check your SendGrid dashboard for delivery stats
- **Gmail**: Check your Gmail sent folder

## 🐛 Troubleshooting

### "Configuration validation failed"

**Problem**: Missing or invalid environment variables

**Solution**:
- Check your `.env` file
- Ensure all required variables are set
- For GitHub Actions, check that secrets are added correctly

### "No grants found"

**Problem**: Search returned no results

**Possible causes**:
- Website structure changed (scraping failed)
- Rate limiting from search engines
- Network connectivity issues

**Solution**:
- Check execution logs for specific errors
- Try running with `--dry-run` to see detailed output
- Consider adding Google Custom Search API for more reliable results

### "Email failed to send"

**Problem**: Email delivery failed

**Solution**:
- **SendGrid**: Check your API key is valid and has permissions
- **Gmail**: Ensure App Password is correct (not your regular password)
- Check recipient email is valid
- Check SendGrid/Gmail quotas

### "Duplicate grants being sent"

**Problem**: Same grants appearing in multiple weeks

**Solution**:
- Check that `grant_history.json` is being committed and pushed
- Ensure GitHub Actions has write permissions
- Verify history file is not being reset

### "GitHub Actions workflow not running"

**Problem**: No automatic execution on Fridays

**Solution**:
- Ensure GitHub Actions is enabled in repository settings
- Check workflow file syntax (`.github/workflows/grant_finder.yml`)
- Verify cron schedule is correct
- GitHub Actions won't run on repos with no activity for 60+ days

## 🔒 Security & Privacy

- **API keys**: Stored as GitHub Secrets (encrypted)
- **Environment variables**: Not committed to repository (`.env` in `.gitignore`)
- **Email content**: Only seen by recipient
- **Grant history**: Public in repository (contains only grant metadata, no sensitive info)

## 📈 Performance

- **Execution time**: 5-15 minutes per run
- **Grants found**: 100-500 raw results → 5-20 relevant matches
- **Network requests**: ~50-100 per execution
- **Cost**: $0 (using free tiers)

## 🔄 Maintenance

### Weekly

- Check email was received
- Review grant quality/relevance
- Optionally apply to grants!

### Monthly

- Review execution logs in `grant_history.json`
- Check for any repeated failures
- Update search queries if needed

### Quarterly

- Update grant sources list (new foundations, URL changes)
- Review and improve eligibility keywords
- Check for Python/dependency updates

## 🎨 Customization

### Change Email Schedule

Edit `.github/workflows/grant_finder.yml`:

```yaml
schedule:
  - cron: '0 14 * * 5'  # Friday 9 AM EST
```

[Use crontab.guru](https://crontab.guru/) to generate new schedules.

### Change Email Format

Edit `src/emailer.py`:
- `_generate_html_email()` for HTML version
- `_generate_text_email()` for plain text version

### Add More Grant Categories

Edit `src/config.py`:

```python
ELIGIBILITY_KEYWORDS = {
    'your_category': ['keyword1', 'keyword2', ...],
    # ...
}
```

Then update scoring in `src/filter.py` → `_calculate_relevance_score()`.

## 📚 Additional Resources

- [SendGrid Documentation](https://docs.sendgrid.com/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Python Requests Documentation](https://requests.readthedocs.io/)

## 🤝 Support

For issues or questions:

1. Check the troubleshooting section above
2. Review GitHub Actions execution logs
3. Check `grant_history.json` for error messages

## 📝 License

This project is created for Vizible Africa's internal use.

## 🎉 Success Criteria

The system is successful if:

- ✅ Runs automatically every Friday at 9 AM EST
- ✅ Searches at least 20 different sources for grants
- ✅ Finds 5-15 relevant grants per week on average
- ✅ Sends professionally formatted email
- ✅ Never sends duplicate grants
- ✅ Never sends expired grants
- ✅ Requires ZERO manual work after setup
- ✅ Has 95%+ uptime over 3 months

---

**Built for Vizible Africa** - Empowering African tech storytelling through automated grant discovery.
