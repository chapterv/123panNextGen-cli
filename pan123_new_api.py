"""
123 Pan OpenAPI Tool
Uses the new official API v2
"""
import requests
import json
import os

class Pan123:
    def __init__(self, token=None):
        self.base_url = "https://open-api.123pan.com/api/v2"
        self.token = token
        self.headers = {
            "User-Agent": "Pan123/1.0",
            "platform": "openapi",
            "Authorization": f"Bearer {token}" if token else ""
        }

    def get_access_token(self, username, password):
        """Get access token (you need to register at https://open.123pan.com)"""
        url = f"{self.base_url}/access_token"
        data = {
            "userName": username,
            "password": password
        }
        try:
            response = requests.post(url, json=data, headers=self.headers)
            result = response.json()
            if result.get("code") == 200:
                self.token = result["data"]["accessToken"]
                self.headers["Authorization"] = f"Bearer {self.token}"
                return True
            else:
                print(f"Login failed: {result}")
                return False
        except Exception as e:
            print(f"Error: {e}")
            return False

    def list_files(self, parent_id=0, limit=100, page=1):
        """List files in directory"""
        url = f"{self.base_url}/file/list"
        params = {
            "parentFileId": parent_id,
            "limit": limit,
            "page": page
        }
        try:
            response = requests.get(url, params=params, headers=self.headers)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def get_file_info(self, file_id):
        """Get file info by ID"""
        url = f"{self.base_url}/file/{file_id}"
        try:
            response = requests.get(url, headers=self.headers)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

def main():
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("=" * 60)
    print("123 Pan OpenAPI Tool (New API v2)")
    print("=" * 60)
    print()
    print("NOTE: This tool requires an API token from https://open.123pan.com")
    print()

    # Check for token in environment
    token = os.environ.get("PAN123_TOKEN")

    if not token:
        print("To use this tool:")
        print("1. Register at https://open.123pan.com")
        print("2. Create an application")
        print("3. Get your access token")
        print("4. Set environment variable: PAN123_TOKEN=your_token")
        print()
        print("Or use the test mode to verify API connectivity...")
        print()

        # Test API connectivity
        print("Testing API connectivity...")
        pan = Pan123()
        result = pan.list_files()
        print(f"API Response: {json.dumps(result, indent=2, ensure_ascii=False)[:500]}")
        return

    pan = Pan123(token)
    print(f"Listing files...")
    result = pan.list_files()
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
