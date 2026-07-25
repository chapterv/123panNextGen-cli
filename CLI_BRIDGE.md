# 123 Pan CLI Bridge & Interactive Terminal

This feature allows you to control the 123 Pan GUI application from the command line via a WebSocket bridge.

## Architecture

```
┌─────────────────┐      WebSocket      ┌─────────────────┐
│   CLI/Terminal  │ ←─────────────────→ │   GUI App       │
│                 │   ws://127.0.0.1    │ (bridge_server) │
└─────────────────┘        :8765        └─────────────────┘
```

## Quick Start

### Option 1: Launch GUI + Terminal Together (Recommended)

```bash
cd 123pan-main
start_all.bat
```

This will:
1. Start the GUI application
2. Wait for it to initialize
3. Launch the interactive terminal

### Option 2: Launch Separately

**Terminal 1 - GUI App:**
```bash
start_with_cli.bat
# or
uv run src/123pan.py
```

**Terminal 2 - Interactive Terminal:**
```bash
start_terminal.bat
# or
uv run pan123_terminal.py
```

## Interactive Terminal Commands

The terminal provides an interactive experience similar to the original exe tool:

| Command | Alias | Description |
|---------|-------|-------------|
| `ls` | - | List files in current directory |
| `cd <num>` | - | Enter a folder by number |
| `cd ..` | - | Go back to parent directory |
| `pwd` | - | Show current path |
| `download <num>` | `d` | Download file or folder |
| `link <num>` | - | Get download link |
| `upload` | `u` | Upload a file |
| `search <keyword>` | `s` | Search for files |
| `info` | - | Show account info |
| `refresh` | `re` | Refresh directory |
| `delete <num>` | `del` | Delete file |
| `mkdir <name>` | - | Create new folder |
| `share <num>` | - | Share file |
| `progress` | `prog` | Show download progress |
| `clear` | - | Clear screen |
| `help` | - | Show help |
| `exit` | - | Exit terminal |

## Terminal Usage Examples

```
  [/] > ls

  #     Name                                Type       Size         Modified
  ------------------------------------------------------------------------------------
  1     Documents                           Folder     -            2024-01-15
  2     Photos                              Folder     -            2024-01-14
  3     report.pdf                         File       1.5 MB       2024-01-13
  4     video.mp4                          File       250 MB       2024-01-12

  Total: 4 items | Current: /

  [/] > cd 1

  Changed to: /Documents

  [/Documents] > ls

  #     Name                                Type       Size         Modified
  ------------------------------------------------------------------------------------
  1     work                                Folder     -            2024-01-15
  2     personal                            Folder     -            2024-01-14
  3     notes.txt                          File       5 KB         2024-01-13

  Total: 3 items | Current: /Documents/

  [/Documents] > d 3

  Starting download: notes.txt
  Type: File
  ID: 12345
  ✓ Download started (Task: abc123)
  Saved to: ~/Downloads/notes.txt

  [/Documents] > prog

  Download Progress:
  ============================================================
  notes.txt: 45% (1.2 MB/s)
  ============================================================

  [/Documents] > exit
  Goodbye!
```

## CLI Commands (Non-Interactive)

For scripting and automation, use the non-interactive CLI:

```bash
# List files
python pan123_cli.py list

# Download file
python pan123_cli.py download 12345

# Get account info
python pan123_cli.py info
```

## Integration with Agents

### Python Example

```python
import asyncio
import websockets
import json

async def list_files():
    async with websockets.connect('ws://127.0.0.1:8765') as ws:
        await ws.send(json.dumps({
            "command": "list",
            "params": {"parent_file_id": 0}
        }))
        response = json.loads(await ws.recv())
        return response['data']['files']

files = asyncio.run(list_files())
```

### Bash Script Example

```bash
#!/bin/bash
# Download multiple files

FILES=(12345 12346 12347)

for FILE_ID in "${FILES[@]}"; do
    python pan123_cli.py download $FILE_ID
done
```

## Troubleshooting

**Cannot connect to bridge server**
- Make sure the GUI app is running
- Check if port 8765 is available
- Verify no firewall is blocking the connection

**Command times out**
- Check if GUI app is responsive
- Try the `refresh` command

**Files not showing**
- Use `ls` to refresh the directory
- Check if you're logged in with `info`

## Notes

- The bridge server runs in the GUI app's process
- Maximum 10 concurrent CLI clients
- All operations use the same session as the GUI
- Download/upload progress is shown in the GUI
- Terminal state is maintained per session
