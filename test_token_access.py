"""
Test what API endpoints your token CAN access
This helps identify what scopes your token actually has
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

WORKBOARD_API_TOKEN = os.getenv('WORKBOARD_API_TOKEN')
BASE_URL = "https://www.myworkboard.com/wb/apis"


def test_endpoint(endpoint, description):
    """Test if an endpoint is accessible"""
    url = f"{BASE_URL}{endpoint}"
    headers = {
        'Authorization': f'Bearer {WORKBOARD_API_TOKEN}',
        'Content-Type': 'application/json'
    }

    print(f"\n{'='*70}")
    print(f"📍 {description}")
    print(f"   Endpoint: {endpoint}")
    print('-'*70)

    try:
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            print(f"   ✅ SUCCESS (200) - You have access!")
            data = response.json()
            print(f"   Response keys: {list(data.keys()) if isinstance(data, dict) else 'List'}")
            return True

        elif response.status_code == 400:
            error = response.json()
            if error.get('error') == 'insufficient_scope':
                print(f"   ❌ BLOCKED (400) - Insufficient scope")
            else:
                print(f"   ⚠️  ERROR (400) - {error}")
            return False

        elif response.status_code == 401:
            print(f"   ❌ UNAUTHORIZED (401) - Authentication failed")
            return False

        elif response.status_code == 404:
            print(f"   ⚠️  NOT FOUND (404) - Endpoint doesn't exist")
            return False

        else:
            print(f"   ⚠️  UNKNOWN ({response.status_code}) - {response.text[:100]}")
            return False

    except Exception as e:
        print(f"   ❌ EXCEPTION - {e}")
        return False


def main():
    print("\n🔬 TOKEN ACCESS SCANNER")
    print("="*70)
    print("Testing various Workboard API endpoints to find what your token can access")
    print("="*70)

    if not WORKBOARD_API_TOKEN:
        print("❌ WORKBOARD_API_TOKEN not found in .env")
        return

    # Test various endpoint categories
    endpoints = [
        # User/Account endpoints
        ("/user/me", "Current User Info"),
        ("/user/profile", "User Profile"),

        # Metric/KR endpoints
        ("/metric/list", "List All Metrics"),
        ("/metric/mymetrics", "My Assigned Metrics"),

        # Scorecard endpoints
        ("/scorecard/list", "List Scorecards"),
        ("/scorecard/get", "Get Scorecard Details"),

        # Objective endpoints
        ("/objective/list", "List Objectives"),
        ("/objective/myobjectives", "My Objectives"),

        # Organization endpoints
        ("/organization/info", "Organization Info"),
        ("/organization/members", "Organization Members"),

        # Team endpoints
        ("/team/list", "List Teams"),
        ("/team/myteams", "My Teams"),

        # Dashboard/reporting
        ("/dashboard/list", "List Dashboards"),
        ("/report/list", "List Reports"),
    ]

    accessible = []
    blocked = []
    not_found = []

    for endpoint, description in endpoints:
        result = test_endpoint(endpoint, description)
        if result:
            accessible.append((endpoint, description))
        elif "BLOCKED" in str(result):
            blocked.append((endpoint, description))
        else:
            not_found.append((endpoint, description))

    # Summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)

    if accessible:
        print(f"\n✅ ACCESSIBLE ENDPOINTS ({len(accessible)}):")
        for endpoint, desc in accessible:
            print(f"   • {desc} - {endpoint}")
    else:
        print("\n❌ NO ACCESSIBLE ENDPOINTS FOUND")

    if blocked:
        print(f"\n🔒 BLOCKED BY SCOPE ({len(blocked)}):")
        for endpoint, desc in blocked:
            print(f"   • {desc} - {endpoint}")

    print("\n" + "="*70)
    print("💡 RECOMMENDATIONS")
    print("="*70)

    if not accessible:
        print("""
⚠️  Your token cannot access ANY tested endpoints!

Possible reasons:
1. Token is for a different API base URL
2. Token needs to be regenerated with correct scopes
3. Your user account lacks permissions in Workboard

Actions:
1. Contact Workboard admin/support
2. Ask: "How do I generate an API token to read metrics via the API?"
3. Show them this error: "insufficient_scope for /apis/metric/list"
""")
    else:
        print(f"""
✅ Your token CAN access {len(accessible)} endpoint(s)!

The accessible endpoints show what scopes your token has.
Compare this with the blocked endpoints to see what's missing.

To access metrics/KRs, you need a token with these additional scopes:
- metrics:read or read:metrics
- krs:read or read:key_results
""")

    print("="*70 + "\n")


if __name__ == '__main__':
    main()
