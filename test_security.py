"""
Security Test Suite
Demonstrates that security measures are working correctly
"""

import os
from dotenv import load_dotenv
from secure_api_client import SecureWorkboardClient, SecurityException, APIException

# Load credentials
load_dotenv()
WORKBOARD_API_TOKEN = os.getenv('WORKBOARD_API_TOKEN')


def test_read_only_operations():
    """Test that read operations work correctly"""
    print("=" * 60)
    print("TEST 1: Read Operations (Should Work)")
    print("=" * 60)

    try:
        client = SecureWorkboardClient(WORKBOARD_API_TOKEN)
        print("✅ Client initialized successfully\n")

        print("Testing get_metrics()...")
        metrics = client.get_metrics()
        print(f"✅ Successfully fetched {len(metrics)} metrics\n")

        print("Testing get_my_metrics()...")
        my_metrics = client.get_my_metrics()
        print(f"✅ Successfully fetched {len(my_metrics)} user metrics\n")

        return True

    except Exception as e:
        print(f"❌ Unexpected error: {e}\n")
        return False


def test_write_operations_blocked():
    """Test that write operations are blocked"""
    print("=" * 60)
    print("TEST 2: Write Operations (Should Be Blocked)")
    print("=" * 60)

    try:
        client = SecureWorkboardClient(WORKBOARD_API_TOKEN)

        # Attempt to call internal request method with POST
        # This simulates what would happen if someone tried to add write operations
        print("Attempting POST request (simulated write operation)...")
        client._make_request('/metric/create', params={'name': 'Test Metric'})

        print("❌ SECURITY FAILURE: Write operation was NOT blocked!\n")
        return False

    except SecurityException as e:
        print(f"✅ Security policy enforced: {e}\n")
        return True

    except Exception as e:
        print(f"⚠️  Unexpected error type: {e}\n")
        return False


def test_unauthorized_endpoint_blocked():
    """Test that non-whitelisted endpoints are blocked"""
    print("=" * 60)
    print("TEST 3: Unauthorized Endpoint (Should Be Blocked)")
    print("=" * 60)

    try:
        client = SecureWorkboardClient(WORKBOARD_API_TOKEN)

        # Attempt to access non-whitelisted endpoint
        print("Attempting to access non-whitelisted endpoint /admin/settings...")
        client._make_request('/admin/settings')

        print("❌ SECURITY FAILURE: Unauthorized endpoint was NOT blocked!\n")
        return False

    except SecurityException as e:
        print(f"✅ Security policy enforced: {e}\n")
        return True

    except Exception as e:
        print(f"⚠️  Unexpected error type: {e}\n")
        return False


def test_token_not_exposed():
    """Test that token is never exposed in logs or error messages"""
    print("=" * 60)
    print("TEST 4: Token Protection (Should Not Expose Token)")
    print("=" * 60)

    try:
        client = SecureWorkboardClient(WORKBOARD_API_TOKEN)

        # Check string representation
        client_str = str(client)
        client_repr = repr(client)

        token_exposed = WORKBOARD_API_TOKEN[:20] in client_str or WORKBOARD_API_TOKEN[:20] in client_repr

        if token_exposed:
            print("❌ SECURITY FAILURE: Token exposed in string representation!\n")
            return False
        else:
            print(f"Client string representation: {client_str}")
            print("✅ Token is NOT exposed in string representation\n")
            return True

    except Exception as e:
        print(f"⚠️  Unexpected error: {e}\n")
        return False


def main():
    """Run all security tests"""
    print("\n" + "=" * 60)
    print("🔒 KR INTEGRITY AGENT - SECURITY TEST SUITE")
    print("=" * 60 + "\n")

    if not WORKBOARD_API_TOKEN:
        print("❌ Error: WORKBOARD_API_TOKEN not found in .env file")
        print("Cannot run security tests without token")
        return

    tests = [
        ("Read Operations", test_read_only_operations),
        ("Write Block", test_write_operations_blocked),
        ("Endpoint Whitelist", test_unauthorized_endpoint_blocked),
        ("Token Protection", test_token_not_exposed),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"Test '{test_name}' crashed: {e}\n")
            results.append((test_name, False))

    # Summary
    print("=" * 60)
    print("SECURITY TEST SUMMARY")
    print("=" * 60)

    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)

    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")

    print(f"\nTotal: {passed_count}/{total_count} tests passed")

    if passed_count == total_count:
        print("\n🎉 All security measures are working correctly!")
    else:
        print(f"\n⚠️  {total_count - passed_count} security test(s) failed - review security implementation")

    print("\n💡 Check api_audit.log to see logged security violations\n")


if __name__ == '__main__':
    main()
