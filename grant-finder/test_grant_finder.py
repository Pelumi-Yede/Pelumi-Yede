#!/usr/bin/env python3
"""
Test script for the Grant Finder system.

This script runs the grant finder in test mode to verify everything works
before the first production run.

Usage:
    python test_grant_finder.py
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))

from src.config import Config
from src.models import Grant
from src.emailer import GrantEmailer


def test_configuration():
    """Test that configuration is valid."""
    print("Testing configuration...")

    # Check email configuration
    if Config.EMAIL_METHOD == 'sendgrid':
        if not Config.SENDGRID_API_KEY:
            print("  ❌ SENDGRID_API_KEY not set")
            return False
        print("  ✓ SendGrid API key configured")

    elif Config.EMAIL_METHOD == 'gmail_smtp':
        if not Config.GMAIL_USER or not Config.GMAIL_APP_PASSWORD:
            print("  ❌ Gmail credentials not set")
            return False
        print("  ✓ Gmail SMTP configured")

    else:
        print(f"  ❌ Unknown EMAIL_METHOD: {Config.EMAIL_METHOD}")
        return False

    # Check recipient
    if not Config.RECIPIENT_EMAIL:
        print("  ❌ RECIPIENT_EMAIL not set")
        return False
    print(f"  ✓ Recipient email: {Config.RECIPIENT_EMAIL}")

    print("✓ Configuration valid\n")
    return True


def test_email_generation():
    """Test email generation with sample grants."""
    print("Testing email generation...")

    # Create sample grants
    sample_grants = [
        Grant(
            title="Google News Initiative Innovation Challenge",
            organization="Google News Initiative",
            url="https://newsinitiative.withgoogle.com/innovation-challenge",
            deadline_text="March 15, 2025",
            amount="$50,000 - $300,000",
            description="Funds innovative journalism projects exploring new models for quality news. Special consideration for underrepresented voices and diverse teams.",
            eligibility=[
                "News organizations globally",
                "Innovative journalism projects",
                "Diverse team perspectives",
                "Digital or hybrid formats"
            ],
            requirements=[
                "Detailed project proposal (10 pages max)",
                "Team composition and experience",
                "Budget and timeline",
                "Success metrics"
            ],
            categories=["Women Founders", "Media/Journalism", "Global"],
            relevance_score=0.95
        ),
        Grant(
            title="Amber Grant for Women",
            organization="WomensNet",
            url="https://ambergrantsforwomen.com/",
            deadline_text="Last day of each month",
            amount="$10,000",
            description="Monthly grant for women entrepreneurs in any industry. One winner per month receives $10,000 to help grow their business.",
            eligibility=[
                "Women business owners",
                "Any industry",
                "All stages of business"
            ],
            requirements=[
                "Brief business description",
                "How grant funds will be used",
                "Basic business information"
            ],
            categories=["Women Founders", "Small Grant (<$50k)"],
            relevance_score=0.75
        )
    ]

    # Generate email
    emailer = GrantEmailer()

    print("  Generating HTML email...")
    html = emailer._generate_html_email(sample_grants)

    if len(html) > 1000:
        print(f"  ✓ HTML email generated ({len(html)} characters)")
    else:
        print("  ❌ HTML email seems too short")
        return False

    print("  Generating plain text email...")
    text = emailer._generate_text_email(sample_grants)

    if len(text) > 200:
        print(f"  ✓ Plain text email generated ({len(text)} characters)")
    else:
        print("  ❌ Plain text email seems too short")
        return False

    print("✓ Email generation working\n")
    return True


def test_dry_run():
    """Test full system in dry-run mode."""
    print("Testing full system (dry-run mode)...")

    # Enable dry run
    Config.DRY_RUN = True

    # Import main function
    from main import main

    print("  Running main function...")
    result = main()

    if result == 0:
        print("✓ Dry-run completed successfully\n")
        return True
    else:
        print("❌ Dry-run failed\n")
        return False


def main():
    """Run all tests."""
    print("="*80)
    print("GRANT FINDER TEST SUITE")
    print("="*80)
    print()

    tests = [
        ("Configuration", test_configuration),
        ("Email Generation", test_email_generation),
        ("Full System (Dry Run)", test_dry_run),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        print(f"[{passed + failed + 1}/{len(tests)}] {test_name}")
        print("-" * 80)

        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"❌ {test_name} FAILED\n")
        except Exception as e:
            failed += 1
            print(f"❌ {test_name} FAILED with exception: {e}\n")
            import traceback
            traceback.print_exc()

    print("="*80)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("="*80)

    if failed == 0:
        print("\n🎉 All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Set up GitHub secrets for production")
        print("2. Enable GitHub Actions workflow")
        print("3. Test with manual workflow trigger")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues before deploying.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
