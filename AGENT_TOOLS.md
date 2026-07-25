# 123 Pan CLI/Agent Tools Comparison

This document compares the different CLI tools available for 123 Pan.

## Architecture Comparison

### 1. WebSocket Bridge (Original Design)
```
Agent → pan123_terminal.py → WebSocket → GUI App → API
```
- ❌ Requires GUI running
- ❌ Complex dependency chain
- ❌ GUI crash = CLI failure
- ✅ Real-time progress updates
- ✅ Interactive mode

### 2. Standalone CLI (pan123_standalone.py)
```
Agent → pan123_standalone.py → API Layer → 123 Pan API
```
- ✅ No GUI required
- ✅ Uses 123pan-nextgen's API layer
- ❌ Requires Python environment with all dependencies
- ✅ Better than bridge, but still has dependencies

### 3. Pure API (pan123_pure.py) ⭐ RECOMMENDED
```
Agent → pan123_pure.py → 123 Pan API (direct)
```
- ✅ **No GUI required**
- ✅ **Minimal dependencies** (only `requests`)
- ✅ **Works anywhere** (servers, CI/CD, containers)
- ✅ **JSON output** for easy parsing
- ✅ **Synchronous operations** - know when tasks complete

## Quick Start

### Option 1: Pure API (Recommended for Agents)

**Requirements:** Python 3.7+ with `requests` package

```bash
# Install requests if not available
pip install requests

# List files
python pan123_pure.py ls

# Get JSON output
python pan123_pure.py --json ls

# Download file
python pan123_pure.py download 12345 -o ./downloads

# Get account info
python pan123_pure.py info
```

### Option 2: Standalone CLI

**Requirements:** Full 123pan-nextgen environment

```bash
cd 123pan-main
uv run pan123_standalone.py ls
uv run pan123_standalone.py --json info
```

### Option 3: Interactive Terminal

**Requirements:** GUI app running

```bash
# Terminal 1: Start GUI
uv run src/123pan.py

# Terminal 2: Start terminal
uv run pan123_terminal.py
```

## Agent Integration Examples

### Python Agent

```python
import subprocess
import json

def list_files():
    """List files using Pure API CLI."""
    result = subprocess.run(
        ["python", "pan123_pure.py", "--json", "ls"],
        capture_output=True,
        text=True
    )
    return json.loads(result.stdout)

def download_file(file_id, save_path="./downloads"):
    """Download a file."""
    result = subprocess.run(
        ["python", "pan123_pure.py", "download", str(file_id), "-o", save_path],
        capture_output=True,
        text=True
    )
    return result.returncode == 0

# Usage
files = list_files()
for f in files:
    print(f"Found: {f['name']}")
```

### Bash Agent

```bash
#!/bin/bash

# List files as JSON
FILES=$(python pan123_pure.py --json ls)

# Parse with jq
echo "$FILES" | jq '.[].name'

# Download specific file
python pan123_pure.py download 12345 -o ./downloads
```

### CI/CD Pipeline

```yaml
# GitHub Actions example
steps:
  - name: Download files from 123 Pan
    run: |
      pip install requests
      python pan123_pure.py download ${{ secrets.FILE_ID }} -o ./artifacts
```

## Command Reference

### Pure API (pan123_pure.py)

| Command | Description | JSON Output |
|---------|-------------|-------------|
| `ls` | List files | `[{id, name, type, size, ...}]` |
| `ls --parent <id>` | List folder contents | Same as above |
| `info` | Get account info | `{username, user_id, space_total, space_used}` |
| `download <id>` | Download file | `{success, filename, save_path}` |
| `link <id>` | Get download URL | `{success, url, filename}` |
| `search <keyword>` | Search files | `[{id, name, type, size}]` |
| `mkdir <name>` | Create folder | `{success, name}` |
| `delete <id>` | Delete file | `{success, file_id}` |

### Interactive Terminal (pan123_terminal.py)

| Command | Alias | Description |
|---------|-------|-------------|
| `ls` | - | List files |
| `cd <num>` | - | Enter folder |
| `cd ..` | - | Go back |
| `download <num>` | `d` | Download file |
| `upload` | `u` | Upload file |
| `search <keyword>` | `s` | Search files |
| `progress` | `prog` | Show progress |
| `info` | - | Account info |
| `mkdir <name>` | - | Create folder |
| `delete <num>` | `del` | Delete file |
| `share <num>` | - | Share file |
| `exit` | - | Exit |

## Configuration

All tools load credentials from the same config file:

- **Windows:** `%APPDATA%/123pan/config.json`
- **Linux/Mac:** `~/.config/123pan/config.json`

The config file is created when you first login via the GUI.

## Performance Comparison

| Metric | Bridge | Standalone | Pure API |
|--------|--------|------------|----------|
| Startup time | 3-5s (GUI) | 1-2s | 0.1s |
| Memory usage | 100MB+ (GUI) | 50MB | 20MB |
| Dependencies | Full Qt stack | Full 123pan | requests only |
| Network calls | Indirect | Direct | Direct |
| Progress updates | Real-time | Async | Polling |

## Recommendations

### For AI Agents
Use **Pure API** (`pan123_pure.py`):
- Minimal dependencies
- JSON output for easy parsing
- Synchronous operations
- Works in any environment

### For Interactive Use
Use **Interactive Terminal** (`pan123_terminal.py`):
- Better user experience
- Visual file browsing
- Real-time progress

### For Automation Scripts
Use **Pure API** with JSON output:
```bash
python pan123_pure.py --json ls | jq '.[].id'
```

## Troubleshooting

### "Config file not found"
- Login via GUI first to create config
- Or specify path: `--config /path/to/config.json`

### "Authorization failed"
- Config may be outdated
- Login via GUI to refresh token

### "Cannot connect"
- Check internet connection
- Verify 123 Pan API is accessible

## Future Improvements

- [ ] Add upload support to Pure API
- [ ] Add progress callbacks
- [ ] Add batch operations
- [ ] Add webhook notifications
- [ ] Add retry logic
