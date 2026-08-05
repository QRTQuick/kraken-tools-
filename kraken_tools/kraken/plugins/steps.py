"""
Reusable command builders for plugins.

These helpers produce :class:`Command` objects for common operations such
as downloading an official installer and adding a directory to the user's
PATH — without ever using a shell pipeline, keeping the allow-list intact.
"""

from __future__ import annotations

from pathlib import Path

from kraken.config import CACHE_DIR, ensure_dirs
from kraken.core.runner import Command


def download(url: str, dest: Path | None = None, label: str = "") -> Command:
    """Download *url* to the cache (or *dest*) with curl."""
    ensure_dirs()
    if dest is None:
        dest = CACHE_DIR / url.rsplit("/", 1)[-1]
    return Command(
        ["curl", "-L", "--fail", "--silent", "--show-error", "-o", str(dest), url],
        label=label or f"Download {url.rsplit('/', 1)[-1]}",
        check_exit=True,
    )


def extract_tar(tarball: Path, destination: str, elevate: bool = True) -> Command:
    """Extract *tarball* into *destination* with GNU tar."""
    return Command(
        ["tar", "-C", destination, "-xzf", str(tarball)],
        label=f"Extract to {destination}",
        elevate=elevate,
    )


def path_line(line: str) -> str:
    """Return the shell export line for a PATH entry."""
    return f'export PATH="{line}:$PATH"'


def ensure_path_command(binary_dir: str) -> Command:
    """
    Append ``binary_dir`` to the user's shell PATH by patching ~/.bashrc and
    ~/.zshrc, but only if the line is not already present.
    """
    home = Path.home()
    files = [f for f in (home / ".bashrc", home / ".zshrc") if f.exists()]
    line = path_line(binary_dir)
    # Build a small embedded python script that patches the rc files idempotently.
    script = (
        "import pathlib,sys;"
        "line=sys.argv[1];"
        "for rc in [pathlib.Path.home()/'.bashrc',pathlib.Path.home()/'.zshrc']:"
        "  if rc.exists():"
        "    s=rc.read_text();"
        "    if line not in s:"
        "      rc.write_text(s+('\\n# added by Kraken Tools\\n'+line+'\\n'))"
    )
    return Command(
        ["python3", "-c", script, line],
        label=f"Add {binary_dir} to PATH",
        elevate=False,
    )
