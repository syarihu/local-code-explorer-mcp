# local-code-explorer-mcp

An MCP (Model Context Protocol) server for exploring code on the local filesystem.

Supports Streamable HTTP transport with CORS, so you can connect directly from browser-based LLM UIs like [llama-server](https://github.com/ggml-org/llama.cpp/tree/master/tools/server).

## Tools

| Tool | Description |
|------|-------------|
| `list_directory` | List contents of a directory |
| `read_file` | Read file contents (up to 1MB) |
| `search_files` | Search for files by glob pattern |
| `search_files_regex` | Search for files by regex pattern |
| `grep` | Search file contents by regex (like grep -rn) |

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
git clone https://github.com/syarihu/local-code-explorer-mcp.git
cd local-code-explorer-mcp
uv sync
```

## Usage

### Streamable HTTP mode (for browser-based UIs)

```bash
uv run python server.py --http --port 9000
```

The server starts at `http://127.0.0.1:9000/mcp`.

Set this URL in your MCP client configuration (e.g. llama-server).

### stdio mode (for Claude Desktop, etc.)

```bash
uv run python server.py
```

Example `mcp_config.json` for Claude Desktop:

```json
{
  "mcpServers": {
    "local-code-explorer": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/local-code-explorer-mcp",
        "run",
        "python",
        "server.py"
      ]
    }
  }
}
```

## Prompt examples

```
List the contents of /home/user/my-project
```

```
Search for Python files under /home/user/my-project
```

```
Use grep to find files containing "def main" in /home/user/my-project
```

```
Read /home/user/my-project/src/main.py and explain the code
```

## License

MIT
