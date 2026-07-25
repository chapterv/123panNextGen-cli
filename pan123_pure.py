"""
123 Pan Pure API - Standalone tool for agents
No dependency on GUI - directly uses 123 Pan API
Perfect for automation and scripting
"""
import json
import asyncio
import argparse
import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

# Fix encoding for Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    import requests
except ImportError:
    print("Error: requests package required. Install with: pip install requests")
    sys.exit(1)


class Pan123API:
    """Pure API client for 123 Pan - No GUI dependency."""

    BASE_URL = "https://www.123pan.cn"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "accept-encoding": "gzip",
            "content-type": "application/json",
            "platform": "android",
            "devicename": "Xiaomi",
            "host": "www.123pan.cn",
            "app-version": "61",
            "x-app-version": "2.4.0",
        })
        self.access_token = None
        self.user_info = None

    def load_credentials(self, config_path: str = None) -> bool:
        """Load credentials from config file."""
        if config_path is None:
            # Default config path
            if sys.platform == "win32":
                config_path = Path(os.environ.get("APPDATA")) / "123pan" / "config.json"
            else:
                config_path = Path.home() / ".config" / "123pan" / "config.json"

        if not config_path.exists():
            print(f"Error: Config file not found: {config_path}")
            return False

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)

            current_account = config.get("currentAccount", "")
            if not current_account:
                print("Error: No account configured")
                return False

            accounts = config.get("accounts", {})
            account = accounts.get(current_account, {})

            if not account:
                print(f"Error: Account {current_account} not found")
                return False

            # Set authorization header
            auth = account.get("authorization", "")
            if auth:
                self.session.headers["Authorization"] = auth
                self.access_token = auth.replace("Bearer ", "")
                print(f"✓ Loaded credentials for: {current_account}")
                return True
            else:
                print("Error: No authorization token found")
                return False

        except Exception as e:
            print(f"Error loading config: {e}")
            return False

    def get_file_info(self, file_id: int) -> Dict:
        """Get file info including etag and s3keyFlag needed for download."""
        try:
            # Search in root directory first
            files = self.list_files(parent_id=0, limit=200)

            # Find the file
            for f in files:
                if f.get("id") == file_id:
                    # Get additional info from API response
                    url = f"{self.BASE_URL}/api/file/info"
                    params = {"fileId": file_id}

                    response = self.session.get(url, params=params)
                    data = response.json()

                    if data.get("code") == 0:
                        file_data = data.get("data", {})
                        return {
                            "id": file_data.get("FileId"),
                            "name": file_data.get("FileName"),
                            "type": "folder" if file_data.get("Type") == 1 else "file",
                            "type_id": file_data.get("Type", 0),
                            "size": file_data.get("Size", 0),
                            "etag": file_data.get("Etag", ""),
                            "s3key_flag": file_data.get("S3KeyFlag", "")
                        }

            return {"error": f"File {file_id} not found"}

        except Exception as e:
            return {"error": str(e)}

    def list_files(self, parent_id: int = 0, limit: int = 100, trashed: bool = False) -> List[Dict]:
        """List files in directory."""
        try:
            url = f"{self.BASE_URL}/api/file/list/new"
            params = {
                "driveId": 0,
                "limit": limit,
                "next": 0,
                "orderBy": "fileId",
                "orderDirection": "desc",
                "parentFileId": parent_id,
                "trashed": str(trashed).lower(),
                "SearchData": "",
                "Page": 1,
                "OnlyLookAbnormalFile": 0
            }

            response = self.session.get(url, params=params)
            data = response.json()

            if data.get("code") == 200 or data.get("code") == 0:
                # API returns files in data.InfoList or data.list
                files = data.get("data", {}).get("InfoList", []) or data.get("data", {}).get("list", [])
                return [{
                    "id": f.get("FileId"),
                    "name": f.get("FileName"),
                    "type": "folder" if f.get("Type") == 1 else "file",
                    "type_id": f.get("Type", 0),
                    "size": f.get("Size", 0),
                    "size_human": self.format_size(f.get("Size", 0)),
                    "modified": f.get("UpdateAt", "-")[:10] if f.get("UpdateAt") else "-",
                    "parent_id": f.get("ParentFileId"),
                    "etag": f.get("Etag", ""),
                    "s3key_flag": f.get("S3KeyFlag", "")
                } for f in files]
            else:
                return [{"error": data.get("message", "Unknown error")}]

        except Exception as e:
            return [{"error": str(e)}]

    def get_file_info(self, file_id: int) -> Dict:
        """Get file info."""
        try:
            url = f"{self.BASE_URL}/api/file/info"
            params = {"fileId": file_id}

            response = self.session.get(url, params=params)
            data = response.json()

            if data.get("code") == 200 or data.get("code") == 0:
                f = data.get("data", {})
                return {
                    "id": f.get("FileId"),
                    "name": f.get("FileName"),
                    "type": "folder" if f.get("Type") == 1 else "file",
                    "size": f.get("Size", 0),
                    "size_human": self.format_size(f.get("Size", 0))
                }
            else:
                return {"error": data.get("message", "Unknown error")}

        except Exception as e:
            return {"error": str(e)}

    def get_download_url(self, file_id: int) -> Dict:
        """Get download URL for a file."""
        try:
            # First get file info from list to get required parameters
            files = self.list_files(parent_id=0, limit=200)
            file_info = None

            for f in files:
                if f.get("id") == file_id:
                    file_info = f
                    break

            if not file_info:
                return {"success": False, "error": f"File {file_id} not found"}

            url = f"{self.BASE_URL}/a/api/file/download_info"
            data = {
                "driveId": 0,
                "etag": file_info.get("etag", ""),
                "fileId": file_id,
                "s3keyFlag": file_info.get("s3key_flag", ""),
                "type": file_info.get("type_id", 0),
                "fileName": file_info.get("name", ""),
                "size": file_info.get("size", 0)
            }

            response = self.session.post(url, json=data)
            result = response.json()

            if result.get("code") == 0:
                download_info = result.get("data", {})
                # Use original filename from file list
                filename = file_info.get("name", f"{file_id}")
                return {
                    "success": True,
                    "url": download_info.get("DownloadUrl"),
                    "filename": filename,
                    "size": file_info.get("size", 0)
                }
            else:
                return {"success": False, "error": result.get("message", "Unknown error")}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def download_file(self, file_id: int, save_path: str = ".") -> Dict:
        """Download a file."""
        try:
            # Get download URL
            url_result = self.get_download_url(file_id)
            if not url_result.get("success"):
                return url_result

            download_url = url_result["url"]
            filename = url_result.get("filename") or f"{file_id}"

            # Download file
            save_dir = Path(save_path)
            save_dir.mkdir(parents=True, exist_ok=True)
            save_file = save_dir / filename

            response = requests.get(download_url, stream=True, timeout=30)
            with open(save_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            return {
                "success": True,
                "file_id": file_id,
                "filename": filename,
                "save_path": str(save_file),
                "size": url_result.get("size")
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_folder(self, name: str, parent_id: int = 0) -> Dict:
        """Create a new folder."""
        try:
            url = f"{self.BASE_URL}/a/api/file/upload_request"
            data = {
                "driveId": 0,
                "etag": "",
                "fileName": name,
                "parentFileId": parent_id,
                "size": 0,
                "type": 1,
                "duplicate": 1,
                "NotReuse": True,
                "event": "newCreateFolder",
                "operateType": 1
            }

            response = self.session.post(url, json=data)
            result = response.json()

            if result.get("code") == 0:
                folder_id = result.get("data", {}).get("Info", {}).get("FileId")
                return {"success": True, "name": name, "folder_id": folder_id}
            else:
                return {"success": False, "error": result.get("message", "Unknown error")}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_file(self, file_id: int) -> Dict:
        """Delete a file (move to trash)."""
        try:
            # First get file info from list
            files = self.list_files(parent_id=0, limit=200)
            file_info = None

            for f in files:
                if f.get("id") == file_id:
                    file_info = f
                    break

            if not file_info:
                return {"success": False, "error": f"File {file_id} not found"}

            url = f"{self.BASE_URL}/a/api/file/trash"
            data = {
                "driveId": 0,
                "fileTrashInfoList": {
                    "FileId": file_id,
                    "FileName": file_info.get("name", ""),
                    "Type": file_info.get("type_id", 0)
                },
                "operation": True
            }

            response = self.session.post(url, json=data)
            result = response.json()

            if result.get("code") == 0:
                return {"success": True, "file_id": file_id}
            else:
                return {"success": False, "error": result.get("message", "Unknown error")}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def search_files(self, keyword: str) -> List[Dict]:
        """Search for files."""
        try:
            url = f"{self.BASE_URL}/api/file/search"
            params = {"keyword": keyword}

            response = self.session.get(url, params=params)
            data = response.json()

            if data.get("code") == 200 or data.get("code") == 0:
                files = data.get("data", {}).get("list", [])
                return [{
                    "id": f.get("FileId"),
                    "name": f.get("FileName"),
                    "type": "folder" if f.get("Type") == 1 else "file",
                    "size": f.get("Size", 0),
                    "size_human": self.format_size(f.get("Size", 0))
                } for f in files]
            else:
                return [{"error": data.get("message", "Unknown error")}]

        except Exception as e:
            return [{"error": str(e)}]

    def get_user_info(self) -> Dict:
        """Get user account info."""
        try:
            url = f"{self.BASE_URL}/b/api/user/info"

            response = self.session.get(url)
            data = response.json()

            if data.get("code") == 200 or data.get("code") == 0:
                user = data.get("data", {})
                return {
                    "username": user.get("Nickname") or user.get("NickName") or user.get("UserName"),
                    "user_id": user.get("UID") or user.get("UserId"),
                    "space_total": self.format_size(user.get("SpacePermanent", 0)),
                    "space_used": self.format_size(user.get("SpaceUsed", 0)),
                    "is_vip": user.get("Vip", False),
                    "file_count": user.get("FileCount", 0)
                }
            else:
                return {"error": data.get("message", "Unknown error")}

        except Exception as e:
            return {"error": str(e)}

    def format_size(self, size_bytes: int) -> str:
        """Format bytes to human readable size."""
        if size_bytes == 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} PB"


def print_json(data: Any):
    """Print data as JSON."""
    print(json.dumps(data, ensure_ascii=False, indent=2))


def print_file_list(files: List[Dict]):
    """Pretty print file list."""
    print(f"\n{'ID':<8} {'Name':<35} {'Type':<10} {'Size':<12} {'Modified'}")
    print("-" * 85)

    for f in files:
        if "error" in f:
            print(f"Error: {f['error']}")
            continue

        fid = f['id']
        name = f['name'][:32] + "..." if len(f['name']) > 35 else f['name']
        ftype = "📁" if f['type'] == 'folder' else "📄"
        size = f['size_human'] if f['type'] != 'folder' else "-"
        modified = f.get('modified', '-')

        print(f"{fid:<8} {name:<35} {ftype:<10} {size:<12} {modified}")

    print(f"\nTotal: {len(files)} items")


async def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="123 Pan Pure API CLI - No GUI required",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s ls                          List root directory
  %(prog)s ls --parent 12345           List specific folder
  %(prog)s info                        Show account info
  %(prog)s download 12345              Download file by ID
  %(prog)s download 12345 -o ./        Download to specific path
  %(prog)s search "document"           Search for files
  %(prog)s mkdir "New Folder"          Create folder
  %(prog)s delete 12345                Delete file
  %(prog)s link 12345                  Get download link

JSON Output (for agents):
  %(prog)s --json ls                   Output as JSON
  %(prog)s --json info                 Output as JSON

Configuration:
  Credentials are loaded from:
  - Windows: %%APPDATA%%/123pan/config.json
  - Linux/Mac: ~/.config/123pan/config.json
        """
    )

    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--config", help="Config file path")

    subparsers = parser.add_subparsers(dest="command", help="Command")

    # List
    list_parser = subparsers.add_parser("ls", help="List files")
    list_parser.add_argument("--parent", type=int, default=0, help="Parent folder ID")

    # Info
    subparsers.add_parser("info", help="Show account info")

    # Download
    dl_parser = subparsers.add_parser("download", help="Download file")
    dl_parser.add_argument("file_id", type=int, help="File ID")
    dl_parser.add_argument("-o", "--output", default=".", help="Output path")

    # Link
    link_parser = subparsers.add_parser("link", help="Get download link")
    link_parser.add_argument("file_id", type=int, help="File ID")

    # Search
    search_parser = subparsers.add_parser("search", help="Search files")
    search_parser.add_argument("keyword", help="Search keyword")

    # Mkdir
    mkdir_parser = subparsers.add_parser("mkdir", help="Create folder")
    mkdir_parser.add_argument("name", help="Folder name")
    mkdir_parser.add_argument("--parent", type=int, default=0, help="Parent folder ID")

    # Delete
    del_parser = subparsers.add_parser("delete", help="Delete file")
    del_parser.add_argument("file_id", type=int, help="File ID")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Initialize API
    api = Pan123API()

    # Load credentials
    if not api.load_credentials(args.config):
        sys.exit(1)

    # Execute command
    result = None

    if args.command == "ls":
        result = api.list_files(args.parent)
        if not args.json:
            print_file_list(result)

    elif args.command == "info":
        result = api.get_user_info()
        if not args.json:
            print(f"\nAccount Info:")
            print(f"  Username: {result.get('username')}")
            print(f"  User ID: {result.get('user_id')}")
            print(f"  Space: {result.get('space_used')} / {result.get('space_total')}")

    elif args.command == "download":
        result = api.download_file(args.file_id, args.output)
        if not args.json:
            if result.get("success"):
                print(f"✓ Downloaded: {result.get('filename')}")
                print(f"  Saved to: {result.get('save_path')}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "link":
        result = api.get_download_url(args.file_id)
        if not args.json:
            if result.get("success"):
                print(f"✓ Download URL: {result.get('url')}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "search":
        result = api.search_files(args.keyword)
        if not args.json:
            print_file_list(result)

    elif args.command == "mkdir":
        result = api.create_folder(args.name, args.parent)
        if not args.json:
            if result.get("success"):
                print(f"✓ Created folder: {args.name}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "delete":
        result = api.delete_file(args.file_id)
        if not args.json:
            if result.get("success"):
                print(f"✓ Deleted file: {args.file_id}")
            else:
                print(f"✗ Error: {result.get('error')}")

    # Output JSON
    if args.json:
        print_json(result)


if __name__ == "__main__":
    asyncio.run(main())
