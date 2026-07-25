"""
123 Pan API Test Script
"""
import requests
import json

def test_api():
    print("=" * 60)
    print("123 Pan API Connection Test")
    print("=" * 60)

    # Test 1: Basic connection
    print("\n[Test 1] Testing basic connection...")
    try:
        response = requests.get("https://www.123pan.com", timeout=10)
        print(f"  Status: {response.status_code}")
        print(f"  Response length: {len(response.text)} bytes")
    except Exception as e:
        print(f"  Error: {e}")
        return

    # Test 2: File list API (no auth needed)
    print("\n[Test 2] Testing file list API...")
    url = "https://www.123pan.com/api/file/list/new"
    params = {
        "driveId": 0,
        "limit": 10,
        "next": 0,
        "orderBy": "fileId",
        "orderDirection": "desc",
        "parentFileId": 0
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://www.123pan.com/"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        print(f"  Status: {response.status_code}")
        print(f"  Headers: {dict(response.headers)}")

        try:
            json_data = response.json()
            print(f"  JSON Response: {json.dumps(json_data, indent=2, ensure_ascii=False)[:500]}")
        except:
            print(f"  Response (non-JSON): {response.text[:200]}")

    except Exception as e:
        print(f"  Error: {e}")

    # Test 3: Login API test
    print("\n[Test 3] Testing login API...")
    url = "https://www.123pan.com/b/api/user/sign_in"
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"  Status: {response.status_code}")
        try:
            json_data = response.json()
            print(f"  JSON Response: {json.dumps(json_data, indent=2, ensure_ascii=False)[:300]}")
        except:
            print(f"  Response: {response.text[:200]}")
    except Exception as e:
        print(f"  Error: {e}")

    print("\n" + "=" * 60)
    print("Test Complete")
    print("=" * 60)

if __name__ == "__main__":
    test_api()
