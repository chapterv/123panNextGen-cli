# 123 Pan - Interactive Terminal

A terminal-based interface for 123 Pan cloud storage, similar to the original exe tool.

## Features

- **Interactive file browsing** - Navigate folders with `cd` and `ls`
- **Download files** - Download individual files or entire folders
- **Upload files** - Upload local files to cloud storage
- **Search** - Search for files by name
- **Progress tracking** - View download progress in real-time
- **File management** - Create folders, delete files, share files

## Quick Start

### Desktop Shortcuts

After running `create_shortcuts.vbs`, you'll have these shortcuts on your desktop:

- **123 Pan** - GUI application only
- **123 Pan Terminal** - Interactive terminal (requires GUI running)
- **123 Pan Full** - GUI + Terminal together (recommended)

### Manual Launch

**Option 1: Launch everything together**
```bash
cd D:\Download\123pan\123pan-main
start_all.bat
```

**Option 2: Launch separately**

Terminal 1 (GUI):
```bash
start_with_cli.bat
```

Terminal 2 (Interactive Terminal):
```bash
start_terminal.bat
```

## Terminal Commands

### Navigation
| Command | Description |
|---------|-------------|
| `ls` | List files in current directory |
| `cd <number>` | Enter folder by number |
| `cd ..` | Go back to parent directory |
| `pwd` | Show current path |

### File Operations
| Command | Description |
|---------|-------------|
| `download <number>` or `d <number>` | Download file or folder |
| `link <number>` | Get download link |
| `upload` or `u` | Upload file (prompts for path) |
| `search <keyword>` or `s <keyword>` | Search for files |
| `delete <number>` or `del <number>` | Delete file |
| `mkdir <name>` | Create new folder |
| `share <number>` | Share file |

### System
| Command | Description |
|---------|-------------|
| `info` | Show account information |
| `refresh` or `re` | Refresh current directory |
| `progress` or `prog` | Show download progress |
| `clear` | Clear screen |
| `help` | Show help |
| `exit` | Exit terminal |

## Example Session

```
  ============================================================
    123 Pan Interactive Terminal
    Type 'help' for available commands
  ============================================================

    ✓ Connected to 123 Pan GUI
    Logged in: Yes

    Loading root directory...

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

## Comparison with Original EXE

| Feature | Original EXE | New Terminal |
|---------|--------------|--------------|
| Login | `log` command | Automatic (GUI handles) |
| List files | `ls` | `ls` |
| Navigate | `cd <num>` | `cd <num>` |
| Download | `download <num>` | `download <num>` or `d <num>` |
| Upload | `upload` | `upload` or `u` |
| Refresh | `re` | `refresh` or `re` |
| Search | N/A | `search <keyword>` |
| Progress | N/A | `progress` |
| Share | `share` | `share <num>` |
| Delete | `delete <num>` | `delete <num>` |
| Create folder | `mkdir <name>` | `mkdir <name>` |
| Get link | `link <num>` | `link <num>` |
| Exit | `exit` | `exit` |

## Requirements

- Python 3.12+
- 123 Pan GUI application running
- websockets package (installed automatically)

## Troubleshooting

**"Cannot connect to 123 Pan GUI"**
- Make sure the GUI app is running
- Check that you started with `start_with_cli.bat` or `start_all.bat`

**"No files showing"**
- Use `ls` to refresh
- Check if you're logged in with `info`

**"Download not starting"**
- Check the GUI app for progress
- Use `progress` to see status

## Files

| File | Description |
|------|-------------|
| `pan123_terminal.py` | Interactive terminal application |
| `pan123_cli.py` | Non-interactive CLI for scripting |
| `start_terminal.bat` | Launch terminal only |
| `start_with_cli.bat` | Launch GUI with bridge server |
| `start_all.bat` | Launch GUI + Terminal together |
| `create_shortcuts.vbs` | Create desktop shortcuts |
