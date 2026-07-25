# 123 Pan CLI 工具集

为123云盘打造的命令行工具，支持Agent自动化操作。

## 快速开始

### 1. 安装依赖

```bash
pip install requests
```

**仅此一个依赖！**

### 2. 认证机制

⚠️ **重要**：CLI工具需要GUI程序保存的登录token

**认证流程：**
```
1. 你先用123pan GUI程序登录（输入账号密码）
2. GUI自动保存token到配置文件
3. CLI工具读取token来调用API
```

**配置文件位置：**
- Windows: `%APPDATA%/123pan/config.json`

**配置文件内容：**
```json
{
  "currentAccount": "15800859510",
  "accounts": {
    "15800859510": {
      "authorization": "Bearer eyJhbGciOiJIUzI1NiIs..."
    }
  }
}
```

**所以：**
- CLI工具**不处理登录**
- 你必须**先用GUI登录一次**
- 之后CLI可以一直使用，直到token过期

### 3. 使用示例

```bash
# 列出文件
python pan123_pure.py ls

# JSON格式输出（适合Agent）
python pan123_pure.py --json ls

# 下载文件
python pan123_pure.py download 11911809 -o ./downloads

# 查看账户信息
python pan123_pure.py info

# 创建文件夹
python pan123_pure.py mkdir "New Folder"

# 删除文件
python pan123_pure.py delete 11911809
```

## 三个工具对比

### 1. pan123_pure.py ⭐ 推荐

| 特性 | 说明 |
|------|------|
| **依赖** | 仅 `requests` |
| **需要GUI** | ❌ 不需要（但需要token） |
| **独立运行** | ✅ 完全独立 |
| **适合Agent** | ✅ 最佳选择 |

**优点：**
- 最轻量，只有一个文件
- 可以在任何环境运行
- JSON输出方便解析

**缺点：**
- 依赖GUI保存的token
- token会过期
- 不支持文件夹递归下载

### 2. pan123_standalone.py

需要完整123pan项目环境，功能更强大。

```bash
cd 123pan-main
uv sync
uv run pan123_standalone.py ls
```

### 3. pan123_terminal.py

交互式终端，需要GUI先运行。

```bash
# 终端1：启动GUI
uv run src/123pan.py

# 终端2：启动终端
uv run pan123_terminal.py
```

## 功能列表

| 功能 | 命令 | 说明 |
|------|------|------|
| 列出文件 | `ls` | 显示文件列表 |
| 下载文件 | `download <id>` | 下载指定文件 |
| 获取链接 | `link <id>` | 获取下载URL |
| 账户信息 | `info` | 查看空间使用 |
| 创建文件夹 | `mkdir <name>` | 新建文件夹 |
| 删除文件 | `delete <id>` | 删除文件 |
| 搜索文件 | `search <keyword>` | 搜索文件 |
| JSON输出 | `--json` | 格式化输出 |

## Agent集成示例

### Python脚本

```python
import subprocess
import json

def list_files():
    """列出所有文件"""
    result = subprocess.run(
        ["python", "pan123_pure.py", "--json", "ls"],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)

def download_file(file_id, save_path="./downloads"):
    """下载文件"""
    result = subprocess.run(
        ["python", "pan123_pure.py", "download", str(file_id), "-o", save_path],
        capture_output=True, text=True
    )
    return result.returncode == 0

# 使用
files = list_files()
for f in files:
    if f['type'] == 'file':
        download_file(f['id'])
```

### Bash脚本

```bash
#!/bin/bash
# 列出文件并下载所有PDF

python pan123_pure.py --json ls | \
  jq -r '.[] | select(.name | endswith(".pdf")) | .id' | \
  while read id; do
    python pan123_pure.py download $id -o ./downloads
  done
```

## 目录结构

```
123pan-cli/
├── pan123_pure.py           ⭐ 推荐：纯API工具
├── pan123_standalone.py     独立CLI版本
├── pan123_terminal.py       交互式终端
├── start_terminal.bat       启动交互式终端
├── start_with_cli.bat       启动GUI+桥接
├── start_all.bat            同时启动GUI+终端
├── pan123_new_api.py        新API测试
├── test_123pan_api.py       API连接测试
├── TERMINAL_README.md       终端说明
├── CLI_BRIDGE.md            桥接说明
└── AGENT_TOOLS.md           Agent指南
```

## 常见问题

### Q: 为什么需要GUI？

A: CLI工具不处理登录，它读取GUI保存的token。你需要先用GUI登录一次。

### Q: Token会过期吗？

A: 会的。如果token过期，需要重新用GUI登录。

### Q: 可以完全不用GUI吗？

A: 目前不行。你需要先用GUI登录一次，之后CLI可以一直使用。

### Q: 支持上传文件吗？

A: 目前不支持。上传需要S3分片上传，实现较复杂。

## 相关文件

- `123pan-exe/` - 原版exe工具
- `123pan-main/` - 123pan-nextgen项目

## 许可证

本项目仅供学习研究使用。
