import os
import pathlib
import glob
import re
import sys
import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.middleware.cors import CORSMiddleware

mcp = FastMCP("LocalFileSearch")

@mcp.tool()
def list_directory(path: str = ".") -> str:
    """List contents of a directory."""
    try:
        p = pathlib.Path(path).expanduser().resolve()
        if not p.exists(): return f"Error: Path {path} does not exist."
        items = [f"{'DIR ' if item.is_dir() else 'FILE'} {item.name}" for item in p.iterdir()]
        return "\n".join(sorted(items))
    except Exception as e: return f"Error: {str(e)}"

@mcp.tool()
def read_file(path: str) -> str:
    """Read the contents of a file."""
    try:
        p = pathlib.Path(path).expanduser().resolve()
        if not p.exists(): return f"Error: File {path} does not exist."
        if p.stat().st_size > 1024 * 1024: return "Error: File too large (>1MB)"
        return p.read_text(encoding="utf-8", errors="replace")
    except Exception as e: return f"Error: {str(e)}"

@mcp.tool()
def search_files(pattern: str, root_path: str = ".", recursive: bool = True) -> str:
    """Search for files matching a glob pattern."""
    try:
        p = pathlib.Path(root_path).expanduser().resolve()
        files = glob.glob(str(p / pattern), recursive=recursive)
        results = [os.path.relpath(f, start=os.getcwd()) for f in files[:100]]
        return "\n".join(results) or "No matches found."
    except Exception as e: return f"Error: {str(e)}"

@mcp.tool()
def search_files_regex(pattern: str, root_path: str = ".", file_pattern: str = "**/*") -> str:
    """Search for files whose names match a regex pattern.

    Args:
        pattern: Regular expression pattern to match against file names.
        root_path: Root directory to search from.
        file_pattern: Glob pattern to pre-filter files (default: all files).
    """
    try:
        p = pathlib.Path(root_path).expanduser().resolve()
        regex = re.compile(pattern)
        matches = []
        for f in p.glob(file_pattern):
            if f.is_file() and regex.search(f.name):
                matches.append(os.path.relpath(f, start=os.getcwd()))
                if len(matches) >= 100:
                    break
        return "\n".join(matches) or "No matches found."
    except re.error as e:
        return f"Error: Invalid regex: {e}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def grep(pattern: str, root_path: str = ".", file_pattern: str = "**/*", max_matches: int = 50) -> str:
    """Search for a regex pattern inside file contents (like grep -rn).

    Args:
        pattern: Regular expression pattern to search for in file contents.
        root_path: Root directory to search from.
        file_pattern: Glob pattern to filter which files to search (e.g. '**/*.py').
        max_matches: Maximum number of matches to return (default: 50).
    """
    try:
        p = pathlib.Path(root_path).expanduser().resolve()
        regex = re.compile(pattern)
        results = []
        for f in p.glob(file_pattern):
            if not f.is_file() or f.stat().st_size > 1024 * 1024:
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if regex.search(line):
                    rel = os.path.relpath(f, start=os.getcwd())
                    results.append(f"{rel}:{i}: {line.rstrip()}")
                    if len(results) >= max_matches:
                        return "\n".join(results) + f"\n... (truncated at {max_matches} matches)"
        return "\n".join(results) or "No matches found."
    except re.error as e:
        return f"Error: Invalid regex: {e}"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    if "--http" in sys.argv:
        port = 9000
        for i, arg in enumerate(sys.argv):
            if arg == "--port" and i + 1 < len(sys.argv):
                port = int(sys.argv[i + 1])

        app = mcp.streamable_http_app()
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_methods=["*"],
            allow_headers=["*"],
            expose_headers=["*"],
        )

        print(f"Starting MCP server (Streamable HTTP) on http://127.0.0.1:{port}/mcp", file=sys.stderr)
        uvicorn.run(app, host="0.0.0.0", port=port)
    else:
        mcp.run(transport="stdio")
