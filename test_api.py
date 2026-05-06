"""
Quick API Explorer - Test Workboard API endpoints
DEBUG VERSION: Tests multiple authentication methods
"""

import os
import requests
from dotenv import load_dotenv
import json

load_dotenv()

WORKBOARD_API_TOKEN = os.getenv('WORKBOARD_API_TOKEN')
WORKBOARD_SCORECARD_ID = os.getenv('WORKBOARD_SCORECARD_ID')


def mask_token(token):
    """Show only first 4 and last 4 chars of token"""
    if not token or len(token) < 12:
        return "***INVALID***"
    return f"{token[:4]}...{token[-4:]}"


def test_auth_method(url, method_name, headers=None, params=None):
    """Test a specific authentication method"""
    print(f"\n  🔍 Method: {method_name}")

    if headers and 'Authorization' in headers:
        # Show masked version of auth header
        auth_value = headers['Authorization']
        if 'Bearer' in auth_value:
            token_part = auth_value.replace('Bearer ', '')
            masked = f"Bearer {mask_token(token_part)}"
        else:
            masked = mask_token(auth_value)
        print(f"     Authorization: {masked}")

    if params and 'access_token' in params:
        print(f"     Query Param: access_token={mask_token(params['access_token'])}")

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        print(f"     Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"     ✅ SUCCESS!")
            print(f"     Response keys: {list(data.keys()) if isinstance(data, dict) else 'List response'}")
            return True, data
        else:
            error_text = response.text[:200]
            print(f"     ❌ Failed: {error_text}")
            return False, response.text

    except Exception as e:
        print(f"     ❌ Exception: {e}")
        return False, str(e)


def test_endpoint(url):
    """Test an endpoint with multiple authentication methods"""
    print(f"\n{'='*70}")
    print(f"Testing: {url}")
    print('='*70)

    # Method 1: Bearer token in header (standard)
    headers_bearer = {
        'Authorization': f'Bearer {WORKBOARD_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    success, data = test_auth_method(url, "Bearer Token (Standard)", headers=headers_bearer)
    if success:
        print("\n📊 Sample Data:")
        print(json.dumps(data, indent=2, default=str)[:800])
        if len(json.dumps(data, default=str)) > 800:
            print("... (truncated)")
        return

    # Method 2: Raw token in header (no Bearer prefix)
    headers_raw = {
        'Authorization': WORKBOARD_API_TOKEN,
        'Content-Type': 'application/json'
    }
    success, data = test_auth_method(url, "Raw Token (No Bearer)", headers=headers_raw)
    if success:
        print("\n📊 Sample Data:")
        print(json.dumps(data, indent=2, default=str)[:800])
        return

    # Method 3: Token as query parameter
    params_token = {
        'access_token': WORKBOARD_API_TOKEN
    }
    headers_basic = {
        'Content-Type': 'application/json'
    }
    success, data = test_auth_method(url, "Query Parameter", headers=headers_basic, params=params_token)
    if success:
        print("\n📊 Sample Data:")
        print(json.dumps(data, indent=2, default=str)[:800])
        return

    # Method 4: Token as API key query param
    params_apikey = {
        'apiKey': WORKBOARD_API_TOKEN
    }
    success, data = test_auth_method(url, "API Key Query Param", headers=headers_basic, params=params_apikey)
    if success:
        print("\n📊 Sample Data:")
        print(json.dumps(data, indent=2, default=str)[:800])
        return

    print("\n  ❌ All authentication methods failed for this endpoint")


def main():
    print("\n🔬 WORKBOARD API DEBUG EXPLORER")
    print("="*70)

    # Step 1: Check .env file loading
    print("\n📋 STEP 1: Environment Variable Loading")
    print("-" * 70)

    env_file_path = os.path.join(os.getcwd(), '.env')
    print(f"Looking for .env at: {env_file_path}")
    print(f".env exists: {os.path.exists(env_file_path)}")

    if not WORKBOARD_API_TOKEN:
        print("❌ WORKBOARD_API_TOKEN not found in .env")
        print("\n💡 Check:")
        print("   1. .env file exists in current directory")
        print("   2. Line format is: WORKBOARD_API_TOKEN=your_token")
        print("   3. No extra spaces or quotes around the token")
        return

    print(f"✅ Token loaded successfully")
    print(f"   Token (masked): {mask_token(WORKBOARD_API_TOKEN)}")
    print(f"   Token length: {len(WORKBOARD_API_TOKEN)} chars")
    print(f"   Token starts with: {WORKBOARD_API_TOKEN[:10]}...")

    # Check for common issues
    if WORKBOARD_API_TOKEN.startswith('"') or WORKBOARD_API_TOKEN.startswith("'"):
        print("   ⚠️  WARNING: Token starts with a quote - this might be wrong!")
    if ' ' in WORKBOARD_API_TOKEN:
        print("   ⚠️  WARNING: Token contains spaces - this might be wrong!")

    if WORKBOARD_SCORECARD_ID:
        print(f"   Scorecard ID: {WORKBOARD_SCORECARD_ID.strip()}")

    # Step 2: Test API endpoints
    print("\n📡 STEP 2: Testing API Endpoints")
    print("-" * 70)

    # Test the correct Workboard API endpoints
    endpoints = [
        "https://www.myworkboard.com/wb/apis/metric/list",
        "https://www.myworkboard.com/wb/apis/metric/mymetrics",
    ]

    if WORKBOARD_SCORECARD_ID:
        scorecard_clean = WORKBOARD_SCORECARD_ID.strip()
        endpoints.extend([
            f"https://www.myworkboard.com/wb/apis/metric/list?scorecardId={scorecard_clean}",
        ])

    for endpoint in endpoints:
        test_endpoint(endpoint)

    print("\n" + "="*70)
    print("🎯 SUMMARY")
    print("="*70)
    print("Look above for any endpoint that shows ✅ SUCCESS")
    print("If all failed, the token might not have the right scopes/permissions")
    print("\n💡 Next steps if all failed:")
    print("   1. Verify token in Workboard Settings → API")
    print("   2. Check token has 'Read' permissions for Metrics/KRs")
    print("   3. Try generating a new token with correct scopes")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
