"""
123 Pan CLI - Standalone agent-friendly tool
No GUI dependency - directly calls 123 Pan API
Supports both interactive and non-interactive (JSON) modes
"""
import json
import asyncio
import argparse
import sys
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

# Import from 123pan-nextgen
sys.path.insert(0, str(Path(__file__).parent / "src"))

from app.common.config import ConfigManager
from app.common.credential import decrypt_credential
from app.api.session import NetSession
from app.api.model import UserInfoModel, DeviceModel


class PanCLI:
    """Standalone CLI for 123 Pan - No GUI required."""

    def __init__(self, json_mode: bool = False):
        self.json_mode = json_mode
        self.session = NetSession()
        self.logged_in = False

    def print(self, *args, **kwargs):
        """Print only in non-JSON mode."""
        if not self.json_mode:
            print(*args, **kwargs)

    def print_json(self, data: Any):
        """Print JSON output."""
        if self.json_mode:
            print(json.dumps(data, ensure_ascii=False, indent=2))

    def format_size(self, size_bytes: int) -> str:
        """Format bytes to human readable size."""
        if size_bytes == 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} PB"

    def load_account(self) -> bool:
        """Load account from config file."""
        try:
            config = ConfigManager.load_config()
            current_account = config.get("currentAccount", "")

            if not current_account:
                self.print("Error: No account configured")
                return False

            accounts = config.get("accounts", {})
            account = accounts.get(current_account, {})

            if not account:
                self.print(f"Error: Account {current_account} not found")
                return False

            # Decrypt password
            password = decrypt_credential(account.get("passWord", ""))

            # Create user info
            user_info = UserInfoModel(
                user_name=account.get("userName", ""),
                password=password,
                uuid=account.get("loginuuid", ""),
                authorization=account.get("authorization", ""),
                device=DeviceModel(
                    os=account.get("osVersion", "Android_13"),
                    type=account.get("deviceType", "M2103K19I")
                )
            )

            # Set session
            self.session.set_user_info(user_info)
            self.logged_in = True

            self.print(f"✓ Logged in as: {current_account}")
            return True

        except Exception as e:
            self.print(f"Error loading account: {e}")
            return False

    async def cmd_list(self, parent_id: int = 0, path: str = "/") -> List[Dict]:
        """List files in directory."""
        try:
            from app.service.file_service import FileService
            file_service = FileService(self.session)

            files = await asyncio.to_thread(file_service.list_files, parent_id)

            file_list = []
            for f in files:
                file_list.append({
                    "id": f.file_id,
                    "name": f.file_name,
                    "type": "folder" if f.is_dir() else "file",
                    "size": f.size,
                    "size_human": self.format_size(f.size),
                    "modified": f.update_at.isoformat() if f.update_at else None,
                    "parent_id": f.parent_file_id
                })

            return file_list

        except Exception as e:
            return [{"error": str(e)}]

    async def cmd_info(self) -> Dict:
        """Get account info."""
        if not self.logged_in:
            return {"error": "Not logged in"}

        user_info = self.session.user_info
        return {
            "username": user_info.user_name,
            "device": user_info.device.type,
            "os": user_info.device.os
        }

    async def cmd_download(self, file_id: int, save_path: str = ".") -> Dict:
        """Download a file."""
        try:
            from app.service.download_service import DownloadService
            download_service = DownloadService(self.session)

            # Run download in thread
            result = await asyncio.to_thread(
                download_service.download_file,
                file_id,
                Path(save_path)
            )

            return {"success": True, "file_id": file_id, "save_path": save_path}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def cmd_upload(self, local_path: str, remote_path: str = "/") -> Dict:
        """Upload a file."""
        try:
            from app.service.upload_service import UploadService
            upload_service = UploadService(self.session)

            result = await asyncio.to_thread(
                upload_service.upload_file,
                Path(local_path),
                remote_path
            )

            return {"success": True, "local_path": local_path, "remote_path": remote_path}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def cmd_search(self, keyword: str) -> List[Dict]:
        """Search for files."""
        try:
            from app.service.file_service import FileService
            file_service = FileService(self.session)

            files = await asyncio.to_thread(file_service.search_files, keyword)

            return [{
                "id": f.file_id,
                "name": f.file_name,
                "type": "folder" if f.is_dir() else "file",
                "size": f.size,
                "size_human": self.format_size(f.size)
            } for f in files]

        except Exception as e:
            return [{"error": str(e)}]

    async def cmd_delete(self, file_id: int) -> Dict:
        """Delete a file."""
        try:
            from app.service.file_service import FileService
            file_service = FileService(self.session)

            result = await asyncio.to_thread(file_service.delete_file, file_id)
            return {"success": True, "file_id": file_id}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def cmd_mkdir(self, name: str, parent_id: int = 0) -> Dict:
        """Create a folder."""
        try:
            from app.service.file_service import FileService
            file_service = FileService(self.session)

            result = await asyncio.to_thread(
                file_service.create_folder,
                name,
                parent_id
            )
            return {"success": True, "name": name}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def cmd_share(self, file_id: int) -> Dict:
        """Share a file."""
        try:
            from app.service.share_service import ShareService
            share_service = ShareService(self.session)

            result = await asyncio.to_thread(share_service.share_file, file_id)
            return {"success": True, "file_id": file_id, "url": result}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def cmd_get_link(self, file_id: int) -> Dict:
        """Get download link."""
        try:
            from app.service.download_service import DownloadService
            download_service = DownloadService(self.session)

            url = await asyncio.to_thread(download_service.get_download_url, file_id)
            return {"success": True, "file_id": file_id, "url": url}

        except Exception as e:
            return {"success": False, "error": str(e)}


async def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="123 Pan CLI - Agent-friendly cloud storage tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s ls                          List root directory
  %(prog)s ls --parent 12345           List specific folder
  %(prog)s info                        Show account info
  %(prog)s download 12345              Download file by ID
  %(prog)s download 12345 -o ./        Download to specific path
  %(prog)s upload ./file.txt           Upload file
  %(prog)s search "document"           Search for files
  %(prog)s mkdir "New Folder"          Create folder
  %(prog)s delete 12345                Delete file
  %(prog)s share 12345                 Share file
  %(prog)s link 12345                  Get download link

JSON Output (for agents):
  %(prog)s --json ls                   Output as JSON
  %(prog)s --json info                 Output as JSON
        """
    )

    parser.add_argument("--json", action="store_true", help="Output as JSON (for agents)")
    parser.add_argument("--account", help="Account to use (default: current)")

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # List
    list_parser = subparsers.add_parser("ls", help="List files")
    list_parser.add_argument("--parent", type=int, default=0, help="Parent folder ID")

    # Info
    subparsers.add_parser("info", help="Show account info")

    # Download
    dl_parser = subparsers.add_parser("download", help="Download file")
    dl_parser.add_argument("file_id", type=int, help="File ID")
    dl_parser.add_argument("-o", "--output", default=".", help="Output path")

    # Upload
    ul_parser = subparsers.add_parser("upload", help="Upload file")
    ul_parser.add_argument("local_path", help="Local file path")
    ul_parser.add_argument("-r", "--remote", default="/", help="Remote path")

    # Search
    search_parser = subparsers.add_parser("search", help="Search files")
    search_parser.add_argument("keyword", help="Search keyword")

    # Delete
    del_parser = subparsers.add_parser("delete", help="Delete file")
    del_parser.add_argument("file_id", type=int, help="File ID")

    # Mkdir
    mkdir_parser = subparsers.add_parser("mkdir", help="Create folder")
    mkdir_parser.add_argument("name", help="Folder name")
    mkdir_parser.add_argument("--parent", type=int, default=0, help="Parent folder ID")

    # Share
    share_parser = subparsers.add_parser("share", help="Share file")
    share_parser.add_argument("file_id", type=int, help="File ID")

    # Link
    link_parser = subparsers.add_parser("link", help="Get download link")
    link_parser.add_argument("file_id", type=int, help="File ID")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Initialize CLI
    cli = PanCLI(json_mode=args.json)

    # Load account
    if not cli.load_account():
        sys.exit(1)

    # Execute command
    result = None

    if args.command == "ls":
        result = await cli.cmd_list(args.parent)
        if not args.json:
            # Pretty print
            print(f"\n{'ID':<8} {'Name':<35} {'Type':<10} {'Size':<12} {'Modified'}")
            print("-" * 85)
            for f in result:
                if "error" in f:
                    print(f"Error: {f['error']}")
                    continue
                fid = f['id']
                name = f['name'][:32] + "..." if len(f['name']) > 35 else f['name']
                ftype = "📁" if f['type'] == 'folder' else "📄"
                size = f['size_human'] if f['type'] != 'folder' else "-"
                modified = f.get('modified', '-')[:10] if f.get('modified') else '-'
                print(f"{fid:<8} {name:<35} {ftype:<10} {size:<12} {modified}")
            print(f"\nTotal: {len(result)} items")

    elif args.command == "info":
        result = await cli.cmd_info()
        if not args.json:
            print(f"\nAccount: {result.get('username')}")
            print(f"Device: {result.get('device')}")
            print(f"OS: {result.get('os')}")

    elif args.command == "download":
        result = await cli.cmd_download(args.file_id, args.output)
        if not args.json:
            if result.get("success"):
                print(f"✓ Downloaded file {args.file_id} to {args.output}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "upload":
        result = await cli.cmd_upload(args.local_path, args.remote)
        if not args.json:
            if result.get("success"):
                print(f"✓ Uploaded {args.local_path} to {args.remote}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "search":
        result = await cli.cmd_search(args.keyword)
        if not args.json:
            print(f"\nSearch results for '{args.keyword}':\n")
            for f in result:
                if "error" in f:
                    print(f"Error: {f['error']}")
                    continue
                ftype = "📁" if f['type'] == 'folder' else "📄"
                print(f"{f['id']:<8} {ftype} {f['name']}")
            print(f"\nTotal: {len(result)} results")

    elif args.command == "delete":
        result = await cli.cmd_delete(args.file_id)
        if not args.json:
            if result.get("success"):
                print(f"✓ Deleted file {args.file_id}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "mkdir":
        result = await cli.cmd_mkdir(args.name, args.parent)
        if not args.json:
            if result.get("success"):
                print(f"✓ Created folder: {args.name}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "share":
        result = await cli.cmd_share(args.file_id)
        if not args.json:
            if result.get("success"):
                print(f"✓ Share link: {result.get('url')}")
            else:
                print(f"✗ Error: {result.get('error')}")

    elif args.command == "link":
        result = await cli.cmd_get_link(args.file_id)
        if not args.json:
            if result.get("success"):
                print(f"✓ Download link: {result.get('url')}")
            else:
                print(f"✗ Error: {result.get('error')}")

    # Output JSON
    if args.json:
        cli.print_json(result)


if __name__ == "__main__":
    asyncio.run(main())
