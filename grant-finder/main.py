#!/usr/bin/env python3
"""
Automated Grant Finder - Main Entry Point

This script searches the web for grant opportunities, filters them based on
Vizible Africa's eligibility criteria, and sends a weekly email digest.

Usage:
    python main.py [--dry-run] [--test]

Options:
    --dry-run    Print email content instead of sending
    --test       Run in test mode (no history update)
"""

import sys
import time
import argparse
from datetime import datetime

# Add src to path
import os
sys.path.insert(0, os.path.dirname(__file__))

from src.config import Config
from src.searcher import GrantSearcher
from src.filter import GrantFilter
from src.storage import GrantStorage
from src.emailer import GrantEmailer


def main():
    """Main execution function."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Automated Grant Finder for Vizible Africa')
    parser.add_argument('--dry-run', action='store_true',
                       help='Print email instead of sending')
    parser.add_argument('--test', action='store_true',
                       help='Test mode (no history update)')
    args = parser.parse_args()

    # Override config if dry-run
    if args.dry_run:
        Config.DRY_RUN = True

    print("="*80)
    print("AUTOMATED GRANT FINDER FOR VIZIBLE AFRICA")
    print("="*80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Mode: {'DRY RUN' if Config.DRY_RUN else 'PRODUCTION'}")
    print("="*80)

    # Validate configuration
    if not Config.validate():
        print("\n❌ Configuration validation failed!")
        print("Please check your .env file and ensure all required variables are set.")
        return 1

    start_time = time.time()

    try:
        # Initialize components
        print("\n[1/6] Initializing components...")
        searcher = GrantSearcher()
        filter_engine = GrantFilter()
        storage = GrantStorage()
        emailer = GrantEmailer()
        print("✓ Components initialized")

        # Search for grants
        print("\n[2/6] Searching for grants...")
        all_grants = searcher.search_all()
        print(f"✓ Found {len(all_grants)} total grants")

        # Filter grants
        print("\n[3/6] Filtering grants by eligibility...")
        filtered_grants = filter_engine.filter_grants(all_grants)
        print(f"✓ {len(filtered_grants)} grants match eligibility criteria")

        # Remove duplicates (already sent)
        print("\n[4/6] Checking for duplicates...")
        new_grants = storage.filter_new_grants(filtered_grants)
        print(f"✓ {len(new_grants)} are new (not previously sent)")

        # Enrich grant information (optional - can be slow)
        if new_grants and len(new_grants) <= 10:
            print("\n[5/6] Enriching grant information...")
            for i, grant in enumerate(new_grants, 1):
                print(f"  Enriching grant {i}/{len(new_grants)}...", end='\r')
                filter_engine.enrich_grant_info(grant)
            print(f"✓ Enriched {len(new_grants)} grants" + " "*20)
        else:
            print("\n[5/6] Skipping enrichment (too many grants or no grants found)")

        # Send email
        print("\n[6/6] Sending email digest...")
        email_sent = emailer.send_grant_digest(new_grants)

        if email_sent:
            print("✓ Email sent successfully")

            # Update history (unless in test mode)
            if not args.test:
                storage.mark_as_sent(new_grants)
                storage.log_execution(
                    grants_found=len(all_grants),
                    grants_filtered=len(filtered_grants),
                    grants_sent=len(new_grants),
                    execution_time=time.time() - start_time,
                    status='success'
                )
                storage.save_history()
                print("✓ History updated")
            else:
                print("⚠ Test mode - history NOT updated")
        else:
            print("❌ Failed to send email")
            return 1

        # Summary
        execution_time = time.time() - start_time
        print("\n" + "="*80)
        print("EXECUTION SUMMARY")
        print("="*80)
        print(f"Total grants found:      {len(all_grants)}")
        print(f"Grants after filtering:  {len(filtered_grants)}")
        print(f"New grants sent:         {len(new_grants)}")
        print(f"Execution time:          {execution_time:.2f} seconds")
        print(f"Status:                  ✓ SUCCESS")
        print("="*80)

        return 0

    except Exception as e:
        execution_time = time.time() - start_time
        print(f"\n❌ ERROR: {str(e)}")
        print(f"Execution failed after {execution_time:.2f} seconds")

        # Log failure
        try:
            storage.log_execution(
                grants_found=0,
                grants_filtered=0,
                grants_sent=0,
                execution_time=execution_time,
                status=f'error: {str(e)}'
            )
            storage.save_history()
        except:
            pass

        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
