# 🚀 Complete Setup Guide for Non-Technical Users

This guide will walk you through setting up the Automated Grant Finder system step-by-step, even if you've never used GitHub or Python before.

**Time Required**: 30-60 minutes
**Difficulty**: Beginner-friendly
**Cost**: $0 (using free tiers)

---

## 📝 What You'll Need

Before starting, gather these accounts/items:

- [ ] GitHub account (free) - [Sign up here](https://github.com/signup)
- [ ] SendGrid account (free) - [Sign up here](https://signup.sendgrid.com/)
- [ ] Your email address: pelumiyede@gmail.com

---

## 🎯 Part 1: Set Up SendGrid (Email Service)

SendGrid will send the weekly grant emails. The free tier allows 100 emails/day, which is more than enough.

### Step 1.1: Create SendGrid Account

1. Go to [https://signup.sendgrid.com/](https://signup.sendgrid.com/)
2. Click **"Try For Free"**
3. Fill in your details:
   - Email: pelumiyede@gmail.com
   - Password: (create a strong password)
   - Company name: Vizible Africa
4. Click **"Create Account"**
5. Verify your email address (check your inbox)

### Step 1.2: Complete SendGrid Setup

1. After verifying, log in to SendGrid
2. You'll see a setup wizard - follow these steps:
   - **Select your experience level**: Choose any option
   - **Tell us about yourself**:
     - Use case: "Transactional Emails"
     - Programming language: "Python"
   - Click **"Get Started"**

### Step 1.3: Create API Key

This is the most important step!

1. In SendGrid dashboard, click **Settings** (in left sidebar)
2. Click **API Keys**
3. Click **Create API Key** (blue button, top right)
4. Fill in:
   - API Key Name: `grant-finder`
   - API Key Permissions: Select **"Full Access"** (easiest option)
5. Click **"Create & View"**
6. **IMPORTANT**: Copy the API key that appears
   - It looks like: `SG.xxxxxxxxxxxxxxxxxxxxx`
   - Save it in a safe place (you won't see it again!)
   - Example: Paste it in a Notes app or Word document labeled "SendGrid API Key"

### Step 1.4: Verify Sender Identity

SendGrid requires you to verify your email before sending:

1. In SendGrid, go to **Settings** → **Sender Authentication**
2. Click **"Verify a Single Sender"**
3. Fill in the form:
   - From Name: Vizible Africa Grant Finder
   - From Email Address: pelumiyede@gmail.com
   - Reply To: pelumiyede@gmail.com
   - Company: Vizible Africa
   - Address/City/State/Zip: (your information)
4. Click **"Create"**
5. Check your email (pelumiyede@gmail.com) for verification email
6. Click the verification link in the email
7. You should see "Sender verified successfully!"

✅ **SendGrid setup complete!**

---

## 🐱 Part 2: Set Up GitHub (Where the Code Lives)

GitHub will host your code and run it automatically every Friday.

### Step 2.1: Create GitHub Account (if you don't have one)

1. Go to [https://github.com/signup](https://github.com/signup)
2. Enter your email: pelumiyede@gmail.com
3. Create a password
4. Choose a username (e.g., "pelumiyede" or "vizibleafrica")
5. Complete the verification puzzle
6. Verify your email address

### Step 2.2: Create a New Repository

1. Log in to GitHub
2. Click the **"+"** icon (top right) → **"New repository"**
3. Fill in:
   - Repository name: `grant-finder`
   - Description: "Automated grant finder for Vizible Africa"
   - Make it **Private** (recommended)
   - Check **"Add a README file"**
4. Click **"Create repository"**

### Step 2.3: Upload the Grant Finder Code

Now we need to upload all the code files to GitHub.

**Option A: Using GitHub Web Interface (Easier)**

1. Download the grant-finder folder to your computer
2. In your GitHub repository, click **"Add file"** → **"Upload files"**
3. Drag and drop ALL files and folders from grant-finder
4. Scroll down, add commit message: "Initial commit - Grant Finder system"
5. Click **"Commit changes"**

**Option B: Using GitHub Desktop (Recommended for future updates)**

1. Download [GitHub Desktop](https://desktop.github.com/)
2. Install and sign in with your GitHub account
3. Click **"Clone a repository"** → Select your `grant-finder` repo
4. Choose where to save it on your computer
5. Copy all grant-finder files into this folder
6. In GitHub Desktop, you'll see all files listed
7. Add summary: "Initial commit - Grant Finder system"
8. Click **"Commit to main"**
9. Click **"Push origin"**

✅ **GitHub setup complete!**

---

## 🔐 Part 3: Add Secrets to GitHub

GitHub "Secrets" store your API keys securely so the automated system can use them.

### Step 3.1: Navigate to Secrets

1. Go to your GitHub repository page
2. Click **"Settings"** tab (top menu)
3. In left sidebar, click **"Secrets and variables"** → **"Actions"**
4. You'll see a page titled "Actions secrets and variables"

### Step 3.2: Add Each Secret

Click **"New repository secret"** for each of these:

#### Secret 1: SENDGRID_API_KEY
- **Name**: `SENDGRID_API_KEY`
- **Value**: Paste your SendGrid API key (starts with `SG.`)
- Click **"Add secret"**

#### Secret 2: RECIPIENT_EMAIL
- **Name**: `RECIPIENT_EMAIL`
- **Value**: `pelumiyede@gmail.com`
- Click **"Add secret"**

#### Secret 3: EMAIL_METHOD
- **Name**: `EMAIL_METHOD`
- **Value**: `sendgrid`
- Click **"Add secret"**

When done, you should see 3 secrets listed.

✅ **Secrets configured!**

---

## ⚙️ Part 4: Enable GitHub Actions

This is what makes it run automatically every Friday.

### Step 4.1: Enable Actions

1. In your GitHub repository, click **"Actions"** tab (top menu)
2. If you see "Workflows aren't being run on this repository":
   - Click **"I understand my workflows, go ahead and enable them"**
3. You should now see "Weekly Grant Finder" workflow listed

### Step 4.2: Check Workflow File

1. In your repository, navigate to: `.github/workflows/grant_finder.yml`
2. Verify the file exists and contains the workflow configuration
3. Look for this line: `cron: '0 14 * * 5'`
   - This means: Run every Friday at 14:00 UTC (9 AM EST)

✅ **GitHub Actions enabled!**

---

## ✅ Part 5: Test the System

Before waiting for Friday, let's test it now!

### Step 5.1: Manual Test Run

1. Go to **Actions** tab in your GitHub repository
2. Click **"Weekly Grant Finder"** (in left sidebar)
3. Click **"Run workflow"** button (top right, might be hidden in a dropdown)
4. Click the green **"Run workflow"** button in the popup
5. The workflow will start running (might take a few seconds to appear)

### Step 5.2: Monitor the Test

1. Click on the workflow run that just appeared
2. Click on "find-grants" job
3. Watch the logs in real-time
4. Look for:
   - ✓ Components initialized
   - ✓ Found X total grants
   - ✓ Email sent successfully

### Step 5.3: Check Your Email

1. Go to your email inbox (pelumiyede@gmail.com)
2. Look for an email with subject: "💰 [X] New Grants for Vizible Africa - [Date]"
3. Open it and verify it looks good

**If you got the email: 🎉 Success! Everything is working!**

**If you didn't get the email**: See Troubleshooting section below

---

## 🎯 Part 6: You're Done!

The system is now fully set up and will:

✅ Run automatically every **Friday at 9:00 AM EST**
✅ Search the entire internet for grants
✅ Filter them for Vizible Africa's eligibility
✅ Send you an email with 5-15 new grants
✅ Never send the same grant twice

### What Happens Next?

1. **This Friday (and every Friday)**: You'll receive an email at 9 AM EST
2. **If grants are found**: You'll get a beautiful email with all the details
3. **If no new grants**: You'll get a brief email saying "No new grants this week"
4. **You do nothing**: The system runs completely automatically

### What You Should Do

- **Check your email every Friday morning**
- **Review the grants** - read them and decide which to apply for
- **Apply to grants** - that's the manual part (the system can't apply for you)
- **Track your applications** - keep notes on which grants you applied to

---

## 🐛 Troubleshooting

### Problem: "No email received"

**Check these:**

1. **Check spam/junk folder** - SendGrid emails sometimes go to spam initially
2. **Check GitHub Actions logs**:
   - Go to Actions → Latest run → find-grants
   - Look for error messages
3. **Check SendGrid dashboard**:
   - Go to SendGrid → Activity
   - See if email was sent
4. **Verify secrets**:
   - Go to Settings → Secrets and variables → Actions
   - Ensure all 3 secrets are added
5. **Check sender verification**:
   - Go to SendGrid → Settings → Sender Authentication
   - Ensure sender is verified

### Problem: "Workflow failed"

**Check GitHub Actions logs**:

1. Go to Actions → Failed run
2. Click on "find-grants"
3. Expand each step to see where it failed
4. Common issues:
   - Missing secrets (see red error about environment variable)
   - SendGrid API key invalid (see "Unauthorized" error)
   - Network timeout (try running again)

### Problem: "Grants are not relevant"

The system learns over time, but you can:

1. Check `grant-finder/src/config.py`
2. Modify `SEARCH_QUERIES` to add more specific searches
3. Adjust `ELIGIBILITY_KEYWORDS` to improve filtering

### Problem: "Same grants appearing multiple weeks"

1. Check that history file is being updated:
   - Go to `grant-finder/data/grant_history.json`
   - Verify it has entries
2. Ensure GitHub Actions has write permissions:
   - Settings → Actions → General
   - Scroll to "Workflow permissions"
   - Select "Read and write permissions"

---

## 📞 Getting Help

If you're still stuck:

1. **Check the detailed README.md** - More technical explanations
2. **Review GitHub Actions logs** - Shows exactly what happened
3. **Check SendGrid activity** - Shows email delivery status
4. **Try manual test again** - Use "Run workflow" button

---

## 🔄 Future Maintenance

### Monthly Check-in (5 minutes)

1. Go to `grant-finder/data/grant_history.json`
2. Look at `execution_log` section
3. Verify recent runs show `"status": "success"`

### Quarterly Update (15 minutes)

1. Review grant sources in `src/config.py`
2. Check if any URLs have changed
3. Add new grant foundations you discover
4. Update search queries based on what's working

### If You Need to Stop It

1. Go to `.github/workflows/grant_finder.yml`
2. Click edit (pencil icon)
3. Comment out the schedule (add `#` before `cron` line):
   ```yaml
   # schedule:
   #   - cron: '0 14 * * 5'
   ```
4. Commit changes

---

## 🎉 Congratulations!

You've successfully set up an automated grant finder that will save you hours of work every week!

**What you've accomplished:**
- ✅ Set up SendGrid for email delivery
- ✅ Created and configured GitHub repository
- ✅ Added secure API keys
- ✅ Enabled automatic scheduling
- ✅ Tested the entire system
- ✅ Will now receive grants every Friday automatically

**Time saved per year**: ~100 hours (2 hours/week × 52 weeks)

---

**Questions?** Review the README.md for more technical details or check the Troubleshooting section above.

**Happy grant hunting! 💰**
