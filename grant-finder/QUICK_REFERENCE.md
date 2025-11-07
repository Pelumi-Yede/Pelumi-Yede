# 📋 Quick Reference Guide

Quick answers to common questions and tasks.

## 🚀 Quick Commands

```bash
# Run test suite
python test_grant_finder.py

# Dry run (print email, don't send)
python main.py --dry-run

# Test mode (send email, don't update history)
python main.py --test

# Production run
python main.py

# Activate virtual environment
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

## 🔑 Required GitHub Secrets

| Secret Name | Value | Required |
|------------|-------|----------|
| `SENDGRID_API_KEY` | Your SendGrid API key | ✅ Yes |
| `RECIPIENT_EMAIL` | pelumiyede@gmail.com | ✅ Yes |
| `EMAIL_METHOD` | sendgrid | ✅ Yes |

## 📧 Email Methods

### SendGrid (Recommended)
```env
SENDGRID_API_KEY=SG.xxxxx
EMAIL_METHOD=sendgrid
```

### Gmail SMTP
```env
GMAIL_USER=your_email@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
EMAIL_METHOD=gmail_smtp
```

## 📅 Schedule

**When**: Every Friday
**Time**: 9:00 AM EST (14:00 UTC)
**Cron**: `0 14 * * 5`

## 📊 Check Status

### View History
```bash
cat grant-finder/data/grant_history.json
```

### Recent Executions
Look at `execution_log` in `grant_history.json`:
```json
{
  "execution_log": [
    {
      "date": "2024-11-08",
      "grants_found": 127,
      "grants_sent": 7,
      "status": "success"
    }
  ]
}
```

### GitHub Actions Logs
1. Go to repository → Actions tab
2. Click latest "Weekly Grant Finder" run
3. Click "find-grants" job
4. View logs

## 🐛 Quick Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| No email received | Check spam, verify SendGrid sender |
| Workflow failed | Check Actions logs, verify secrets |
| Same grants repeated | Check history file is being committed |
| Workflow not running | Enable Actions in repository settings |

## 🔧 Quick Edits

### Change Schedule
Edit `.github/workflows/grant_finder.yml`:
```yaml
schedule:
  - cron: '0 14 * * 5'  # Modify this line
```

### Add Search Query
Edit `src/config.py` → `SEARCH_QUERIES` list:
```python
SEARCH_QUERIES = [
    "your new search query here",
    # ... existing queries
]
```

### Add Grant Source
Edit `src/config.py` → `GRANT_SOURCES` list:
```python
GRANT_SOURCES = [
    {
        'name': 'Your Foundation',
        'url': 'https://example.com/grants',
        'type': 'media'
    },
    # ... existing sources
]
```

## 📱 Manual Trigger

1. Go to repository → Actions tab
2. Click "Weekly Grant Finder"
3. Click "Run workflow" → "Run workflow"

## 🛑 Stop/Pause System

### Temporarily Disable
Comment out schedule in `.github/workflows/grant_finder.yml`:
```yaml
# schedule:
#   - cron: '0 14 * * 5'
```

### Permanently Delete
Delete `.github/workflows/grant_finder.yml`

## 📈 Success Metrics

Check if system is working well:

✅ **Execution time**: 5-15 minutes
✅ **Grants found**: 100-500 total
✅ **Grants sent**: 5-15 new per week
✅ **Relevance**: 90%+ are actually relevant
✅ **Uptime**: 95%+ successful runs

View in `grant_history.json` → `execution_log`

## 🔗 Useful Links

- **SendGrid Dashboard**: https://app.sendgrid.com/
- **GitHub Repository**: Your repo URL
- **Cron Schedule Helper**: https://crontab.guru/

## 📞 Support Checklist

Before asking for help:

- [ ] Checked spam/junk folder
- [ ] Reviewed GitHub Actions logs
- [ ] Verified all secrets are set
- [ ] Checked SendGrid activity
- [ ] Tried manual workflow trigger
- [ ] Reviewed error messages in logs

## 💡 Pro Tips

1. **First Friday**: Expect more grants than usual (initial batch)
2. **Spam folder**: First few emails might go to spam - mark as "Not Spam"
3. **History file**: Never delete `grant_history.json` or you'll get duplicates
4. **Test first**: Always test with `--dry-run` before production
5. **Monitor monthly**: Check execution logs once a month
