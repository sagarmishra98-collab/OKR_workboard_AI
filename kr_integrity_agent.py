"""
KR Integrity Agent - Monitors KRs and alerts on stale updates
Uses secure read-only API client to prevent accidental writes
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from secure_api_client import SecureWorkboardClient, SecurityException, APIException

# Load credentials from .env file
load_dotenv()

WORKBOARD_API_TOKEN = os.getenv('WORKBOARD_API_TOKEN')
SLACK_WEBHOOK_URL = os.getenv('SLACK_WEBHOOK_URL')
WORKBOARD_SCORECARD_ID = os.getenv('WORKBOARD_SCORECARD_ID')


def fetch_krs_from_workboard():
    """
    Fetches all KRs (metrics) from Workboard using secure read-only client.
    Returns a list of KRs with their details.
    """
    print("📊 Fetching KRs from Workboard (read-only mode)...\n")

    try:
        # Initialize secure client
        client = SecureWorkboardClient(WORKBOARD_API_TOKEN)

        # Try to fetch metrics
        print("🔍 Attempting to fetch metrics...")
        krs = client.get_metrics(scorecard_id=WORKBOARD_SCORECARD_ID)

        if krs:
            print(f"\n✅ Found {len(krs)} metrics")
            if krs:
                print(f"Sample metric keys: {list(krs[0].keys())}")
            return krs

        # If no metrics found, try fetching user's assigned metrics
        print("\n🔍 Attempting to fetch user's assigned metrics...")
        krs = client.get_my_metrics(scorecard_id=WORKBOARD_SCORECARD_ID)

        if krs:
            print(f"\n✅ Found {len(krs)} user metrics")
            if krs:
                print(f"Sample metric keys: {list(krs[0].keys())}")
            return krs

        print("\n⚠️  No metrics found")
        return []

    except SecurityException as e:
        print(f"\n🔒 Security Policy Violation: {e}")
        print("This operation was blocked to protect data integrity.")
        return []

    except APIException as e:
        print(f"\n❌ API Error: {e}")
        print("💡 TIP: Verify your WORKBOARD_API_TOKEN is correct in the .env file")
        return []

    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return []


def check_stale_krs(krs, days_threshold=7):
    """
    Checks which KRs haven't been updated in the last X days.
    Returns a list of stale KRs.
    """
    print(f"🔍 Checking for KRs not updated in {days_threshold}+ days...\n")

    stale_krs = []
    now = datetime.now()
    threshold_date = now - timedelta(days=days_threshold)

    for kr in krs:
        kr_name = kr.get('name') or kr.get('title') or kr.get('metricName') or 'Unknown KR'

        # Try different possible field names for last updated date
        last_updated_str = (kr.get('lastUpdated') or
                           kr.get('updatedAt') or
                           kr.get('lastModified') or
                           kr.get('updated') or
                           kr.get('modifiedDate'))

        if not last_updated_str:
            print(f"⚠️  {kr_name}: No last updated date found, skipping")
            print(f"   Available fields: {list(kr.keys())}")
            continue

        # Parse the date (adjust format based on Workboard's actual format)
        try:
            # Try ISO format first (e.g., "2026-04-10T12:00:00Z")
            last_updated = datetime.fromisoformat(last_updated_str.replace('Z', '+00:00'))
        except:
            try:
                # Try other common formats
                last_updated = datetime.strptime(last_updated_str, '%Y-%m-%d')
            except:
                print(f"⚠️  {kr_name}: Could not parse date '{last_updated_str}', skipping")
                continue

        # Remove timezone info for comparison
        if last_updated.tzinfo:
            last_updated = last_updated.replace(tzinfo=None)

        days_since_update = (now - last_updated).days

        if last_updated < threshold_date:
            stale_krs.append({
                'name': kr_name,
                'last_updated': last_updated,
                'days_since_update': days_since_update
            })
            print(f"🔴 STALE: {kr_name} (last updated {days_since_update} days ago)")
        else:
            print(f"🟢 OK: {kr_name} (last updated {days_since_update} days ago)")

    print(f"\n📋 Found {len(stale_krs)} stale KRs\n")
    return stale_krs


def send_slack_notification(kr):
    """
    Sends a Slack notification for a stale KR.
    """
    kr_name = kr['name']
    last_updated = kr['last_updated'].strftime('%Y-%m-%d')
    days_since = kr['days_since_update']

    message = {
        'text': f"🚨 *KR Update Overdue*",
        'blocks': [
            {
                'type': 'header',
                'text': {
                    'type': 'plain_text',
                    'text': '🚨 KR Update Overdue'
                }
            },
            {
                'type': 'section',
                'fields': [
                    {
                        'type': 'mrkdwn',
                        'text': f"*KR Name:*\n{kr_name}"
                    },
                    {
                        'type': 'mrkdwn',
                        'text': f"*Last Updated:*\n{last_updated}"
                    }
                ]
            },
            {
                'type': 'section',
                'text': {
                    'type': 'mrkdwn',
                    'text': f"This KR hasn't been updated in *{days_since} days*. Please review and update."
                }
            }
        ]
    }

    try:
        response = requests.post(SLACK_WEBHOOK_URL, json=message)
        response.raise_for_status()
        print(f"✅ Slack notification sent for: {kr_name}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send Slack notification for {kr_name}: {e}")
        return False


def main():
    """
    Main function that runs the KR integrity check.
    """
    print("\n" + "="*60)
    print("🤖 KR INTEGRITY AGENT STARTED")
    print("="*60 + "\n")

    # Validate environment variables
    if not WORKBOARD_API_TOKEN:
        print("❌ Error: WORKBOARD_API_TOKEN not found in .env file")
        return

    if not SLACK_WEBHOOK_URL:
        print("❌ Error: SLACK_WEBHOOK_URL not found in .env file")
        return

    if not WORKBOARD_SCORECARD_ID:
        print("❌ Error: WORKBOARD_SCORECARD_ID not found in .env file")
        return

    # Step 1: Fetch KRs from Workboard
    krs = fetch_krs_from_workboard()

    if not krs:
        print("⚠️  No KRs found or error occurred. Exiting.")
        return

    # Step 2: Check which KRs are stale
    stale_krs = check_stale_krs(krs, days_threshold=7)

    if not stale_krs:
        print("🎉 All KRs are up to date! No notifications needed.\n")
        return

    # Step 3: Send Slack notifications for each stale KR
    print("📤 Sending Slack notifications...\n")
    sent_count = 0

    for kr in stale_krs:
        if send_slack_notification(kr):
            sent_count += 1

    # Final summary
    print("\n" + "="*60)
    print(f"✅ COMPLETE: Sent {sent_count}/{len(stale_krs)} notifications")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
