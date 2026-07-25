"""
123 Pan Interactive Terminal
Similar to the original exe tool - interactive CLI with file browsing
"""
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

try:
    import websockets
except ImportError:
    print("Error: websockets package required. Install with: pip install websockets")
    sys.exit(1)


class PanTerminal:
    """Interactive terminal for 123 Pan."""

    def __init__(self, server_url: str = "ws://127.0.0.1:8765"):
        self.server_url = server_url
        self.current_path = "/"
        self.current_dir_id = 0
        self.file_cache: Dict[int, dict] = {}
        self.path_history: List[tuple] = []
        self.connected = False
        self.download_progress: Dict[str, dict] = {}

    def print_banner(self):
        """Print welcome banner."""
        print("\n" + "=" * 60)
        print("  123 Pan Interactive Terminal")
        print("  Type 'help' for available commands")
        print("=" * 60 + "\n")

    def print_help(self):
        """Print help information."""
        help_text = """
Available Commands:
  ls, list              List files in current directory
  cd <folder_id>        Enter a folder
  cd ..                 Go back to parent directory
  pwd                   Show current path

  download <file_id>    Download a file or folder
  link <file_id>        Get download link
  upload                Upload a file (will prompt for path)

  search <keyword>      Search for files
  info                  Show account info
  refresh               Refresh current directory

  share <file_id>       Share a file
  delete <file_id>      Delete a file
  mkdir <name>          Create new folder

  progress              Show download progress
  clear                 Clear screen
  help                  Show this help
  exit                  Exit terminal
        """
        print(help_text)

    async def send_command(self, command: str, params: dict = None) -> dict:
        """Send command to bridge server."""
        try:
            async with websockets.connect(self.server_url) as ws:
                message = {
                    "command": command,
                    "params": params or {}
                }
                await ws.send(json.dumps(message))
                response = await asyncio.wait_for(ws.recv(), timeout=30)
                return json.loads(response)
        except websockets.exceptions.ConnectionRefused:
            return {"success": False, "error": "Cannot connect to 123 Pan GUI. Make sure it's running."}
        except asyncio.TimeoutError:
            return {"success": False, "error": "Command timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def format_size(self, size_bytes: int) -> str:
        """Format bytes to human readable size."""
        if size_bytes == 0:
            return "-"
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} PB"

    def format_time(self, timestamp) -> str:
        """Format timestamp."""
        if isinstance(timestamp, (int, float)):
            return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
        return str(timestamp)

    def print_file_list(self, files: List[dict], show_index: bool = True):
        """Pretty print file list with index numbers."""
        if not files:
            print("\n  (empty directory)\n")
            return

        # Clear cache and rebuild
        self.file_cache.clear()

        print(f"\n  {'#':<6} {'Name':<35} {'Type':<10} {'Size':<12} {'Modified'}")
        print("  " + "-" * 85)

        for idx, f in enumerate(files, 1):
            file_id = f.get("FileId", 0)
            name = f.get("FileName", "Unknown")
            is_dir = f.get("Type") == 1
            file_type = "📁 Folder" if is_dir else "📄 File"
            size = self.format_size(f.get("Size", 0)) if not is_dir else "-"
            modified = self.format_time(f.get("UpdateAt", ""))

            # Cache file info
            self.file_cache[idx] = f
            self.file_cache[file_id] = f

            # Truncate long names
            display_name = name[:32] + "..." if len(name) > 35 else name

            print(f"  {idx:<4} {display_name:<35} {file_type:<10} {size:<12} {modified}")

        print(f"\n  Total: {len(files)} items | Current: {self.current_path}")

    async def cmd_ls(self, args: List[str]):
        """List files in current directory."""
        result = await self.send_command("list", {
            "parent_file_id": self.current_dir_id
        })

        if result.get("success"):
            files = result["data"]["files"]
            self.file_cache.clear()
            self.print_file_list(files)
        else:
            print(f"  Error: {result.get('error', 'Unknown error')}")

    async def cmd_cd(self, args: List[str]):
        """Change directory."""
        if not args:
            print("  Usage: cd <folder_number> or cd ..")
            return

        target = args[0]

        if target == "..":
            if self.path_history:
                self.current_dir_id, self.current_path = self.path_history.pop()
                print(f"  Changed to: {self.current_path}")
                await self.cmd_ls([])
            else:
                print("  Already at root directory")
            return

        try:
            idx = int(target)
            if idx in self.file_cache:
                f = self.file_cache[idx]
                if f.get("Type") == 1:  # Is folder
                    self.path_history.append((self.current_dir_id, self.current_path))
                    self.current_dir_id = f.get("FileId", 0)
                    self.current_path = f"{self.current_path}{f.get('FileName', '')}/"
                    print(f"  Changed to: {self.current_path}")
                    await self.cmd_ls([])
                else:
                    print("  Not a folder. Use 'download' to download files.")
            else:
                print(f"  Invalid number: {target}")
        except ValueError:
            print(f"  Invalid input: {target}")

    async def cmd_download(self, args: List[str]):
        """Download file or folder."""
        if not args:
            print("  Usage: download <number>")
            return

        try:
            idx = int(args[0])
            if idx in self.file_cache:
                f = self.file_cache[idx]
                file_id = f.get("FileId")
                file_name = f.get("FileName", "Unknown")
                is_dir = f.get("Type") == 1

                print(f"  Starting download: {file_name}")
                print(f"  Type: {'Folder' if is_dir else 'File'}")
                print(f"  ID: {file_id}")

                result = await self.send_command("download", {
                    "file_id": file_id,
                    "save_path": str(Path.home() / "Downloads")
                })

                if result.get("success"):
                    task_id = result["data"]["task_id"]
                    self.download_progress[task_id] = {
                        "name": file_name,
                        "status": "downloading",
                        "progress": 0
                    }
                    print(f"  ✓ Download started (Task: {task_id})")
                    print(f"  Saved to: ~/Downloads/{file_name}")
                else:
                    print(f"  ✗ Error: {result.get('error')}")
            else:
                print(f"  Invalid number: {args[0]}")
        except ValueError:
            print(f"  Invalid input: {args[0]}")

    async def cmd_link(self, args: List[str]):
        """Get download link."""
        if not args:
            print("  Usage: link <number>")
            return

        try:
            idx = int(args[0])
            if idx in self.file_cache:
                f = self.file_cache[idx]
                file_id = f.get("FileId")
                file_name = f.get("FileName", "Unknown")

                result = await self.send_command("get_link", {
                    "file_id": file_id
                })

                if result.get("success"):
                    url = result["data"].get("url", "")
                    print(f"  Download link for: {file_name}")
                    print(f"  {url}")
                else:
                    print(f"  Error: {result.get('error')}")
            else:
                print(f"  Invalid number: {args[0]}")
        except ValueError:
            print(f"  Invalid input: {args[0]}")

    async def cmd_upload(self, args: List[str]):
        """Upload file."""
        if args:
            local_path = args[0]
        else:
            local_path = input("  Enter local file path: ").strip()

        if not local_path:
            print("  No file path provided")
            return

        path = Path(local_path)
        if not path.exists():
            print(f"  File not found: {local_path}")
            return

        print(f"  Uploading: {path.name}")
        result = await self.send_command("upload", {
            "local_path": str(path.absolute()),
            "remote_path": self.current_path
        })

        if result.get("success"):
            print(f"  ✓ Upload started")
        else:
            print(f"  ✗ Error: {result.get('error')}")

    async def cmd_search(self, args: List[str]):
        """Search for files."""
        if not args:
            keyword = input("  Enter search keyword: ").strip()
        else:
            keyword = " ".join(args)

        if not keyword:
            print("  No keyword provided")
            return

        print(f"  Searching for: {keyword}")
        result = await self.send_command("search", {"keyword": keyword})

        if result.get("success"):
            files = result["data"]["files"]
            if files:
                self.file_cache.clear()
                self.print_file_list(files)
            else:
                print("  No files found")
        else:
            print(f"  Error: {result.get('error')}")

    async def cmd_info(self, args: List[str]):
        """Show account info."""
        result = await self.send_command("info")
        if result.get("success"):
            data = result["data"]
            print(f"\n  Account Information:")
            print(f"  {'='*40}")
            print(f"  Username: {data.get('username')}")
            print(f"  Device: {data.get('device', {}).get('type')}")
            print(f"  OS: {data.get('device', {}).get('os')}")
            print(f"  {'='*40}\n")
        else:
            print(f"  Error: {result.get('error')}")

    async def cmd_refresh(self, args: List[str]):
        """Refresh current directory."""
        print("  Refreshing...")
        await self.cmd_ls([])

    async def cmd_delete(self, args: List[str]):
        """Delete file."""
        if not args:
            print("  Usage: delete <number>")
            return

        try:
            idx = int(args[0])
            if idx in self.file_cache:
                f = self.file_cache[idx]
                file_id = f.get("FileId")
                file_name = f.get("FileName", "Unknown")

                confirm = input(f"  Delete '{file_name}'? (y/N): ").strip().lower()
                if confirm != 'y':
                    print("  Cancelled")
                    return

                result = await self.send_command("delete", {"file_id": file_id})
                if result.get("success"):
                    print(f"  ✓ Deleted: {file_name}")
                    await self.cmd_ls([])
                else:
                    print(f"  ✗ Error: {result.get('error')}")
            else:
                print(f"  Invalid number: {args[0]}")
        except ValueError:
            print(f"  Invalid input: {args[0]}")

    async def cmd_mkdir(self, args: List[str]):
        """Create new folder."""
        if not args:
            folder_name = input("  Enter folder name: ").strip()
        else:
            folder_name = " ".join(args)

        if not folder_name:
            print("  No folder name provided")
            return

        result = await self.send_command("create_folder", {
            "name": folder_name,
            "parent_id": self.current_dir_id
        })

        if result.get("success"):
            print(f"  ✓ Created folder: {folder_name}")
            await self.cmd_ls([])
        else:
            print(f"  ✗ Error: {result.get('error')}")

    async def cmd_share(self, args: List[str]):
        """Share file."""
        if not args:
            print("  Usage: share <number>")
            return

        try:
            idx = int(args[0])
            if idx in self.file_cache:
                f = self.file_cache[idx]
                file_id = f.get("FileId")
                file_name = f.get("FileName", "Unknown")

                result = await self.send_command("share", {"file_id": file_id})
                if result.get("success"):
                    share_url = result["data"].get("url", "")
                    print(f"  Share link for: {file_name}")
                    print(f"  {share_url}")
                else:
                    print(f"  Error: {result.get('error')}")
            else:
                print(f"  Invalid number: {args[0]}")
        except ValueError:
            print(f"  Invalid input: {args[0]}")

    async def cmd_progress(self, args: List[str]):
        """Show download progress."""
        result = await self.send_command("get_progress")
        if result.get("success"):
            tasks = result["data"].get("tasks", [])
            if tasks:
                print(f"\n  Download Progress:")
                print(f"  {'='*60}")
                for task in tasks:
                    name = task.get("name", "Unknown")
                    progress = task.get("progress", 0)
                    speed = task.get("speed", "0 KB/s")
                    print(f"  {name}: {progress}% ({speed})")
                print(f"  {'='*60}\n")
            else:
                print("  No active downloads")
        else:
            print("  Error getting progress")

    async def process_command(self, cmd: str, args: List[str]):
        """Process user command."""
        commands = {
            "ls": self.cmd_ls,
            "cd": self.cmd_cd,
            "download": self.cmd_download,
            "d": self.cmd_download,
            "link": self.cmd_link,
            "upload": self.cmd_upload,
            "u": self.cmd_upload,
            "search": self.cmd_search,
            "s": self.cmd_search,
            "info": self.cmd_info,
            "refresh": self.cmd_refresh,
            "re": self.cmd_refresh,
            "delete": self.cmd_delete,
            "del": self.cmd_delete,
            "mkdir": self.cmd_mkdir,
            "share": self.cmd_share,
            "progress": self.cmd_progress,
            "prog": self.cmd_progress,
            "clear": lambda a: os.system('cls' if os.name == 'nt' else 'clear'),
            "help": lambda a: self.print_help(),
        }

        if cmd in commands:
            await commands[cmd](args)
        elif cmd.isdigit():
            # Direct number = cd to folder or download file
            await self.cmd_cd([cmd])
        elif cmd == "exit" or cmd == "quit":
            print("  Goodbye!")
            return False
        else:
            print(f"  Unknown command: {cmd}. Type 'help' for available commands.")

        return True

    async def run(self):
        """Run interactive terminal."""
        self.print_banner()

        # Test connection
        result = await self.send_command("status")
        if result.get("success"):
            print("  ✓ Connected to 123 Pan GUI")
            print(f"  Logged in: {'Yes' if result['data'].get('logged_in') else 'No'}")
        else:
            print("  ✗ Cannot connect to 123 Pan GUI")
            print("  Make sure the GUI app is running with: start_with_cli.bat")
            return

        # Load root directory
        print("\n  Loading root directory...")
        await self.cmd_ls([])

        # Interactive loop
        print("\n" + "-" * 60)
        while True:
            try:
                user_input = input(f"\n  [{self.current_path}] > ").strip()
                if not user_input:
                    continue

                parts = user_input.split()
                cmd = parts[0].lower()
                args = parts[1:]

                should_continue = await self.process_command(cmd, args)
                if not should_continue:
                    break

            except KeyboardInterrupt:
                print("\n  Use 'exit' to quit")
            except EOFError:
                print("\n  Goodbye!")
                break


async def main():
    """Main entry point."""
    terminal = PanTerminal()
    await terminal.run()


if __name__ == "__main__":
    asyncio.run(main())
