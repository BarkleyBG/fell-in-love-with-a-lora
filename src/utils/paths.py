"""Path helpers for the pipeline.

On Google Colab, paths under data/ and output/ are routed to Google Drive
so they persist across sessions. Code (this repo) is cloned fresh each session.

Override the Drive location by setting the DRIVE_ROOT environment variable:
    export DRIVE_ROOT=/content/drive/MyDrive/some/other/path
"""

import os
from pathlib import Path

# On Colab, these top-level directories live on Drive (large, persistent data).
# Everything else (src/, config/, scripts/, keyframes.csv) stays in the repo.
_DRIVE_PREFIXES = ("data", "output")

_DEFAULT_DRIVE_ROOT = Path("/content/drive/MyDrive/projects/fell-in-love-with-a-lora")


def is_colab() -> bool:
    """Return True when running inside Google Colab."""
    try:
        import google.colab  # noqa: F401
        return True
    except ImportError:
        return False


def project_root() -> Path:
    """Return the repository root (parent of src/)."""
    return Path(__file__).resolve().parent.parent.parent


def drive_root() -> Path:
    """Return the Drive project root on Colab, or project_root() locally.

    Set DRIVE_ROOT env var to override the default Drive path.
    """
    if is_colab():
        env_override = os.environ.get("DRIVE_ROOT")
        return Path(env_override) if env_override else _DEFAULT_DRIVE_ROOT
    return project_root()


def resolve_path(relative_path: str) -> Path:
    """Resolve a config-relative path.

    On Colab, paths starting with data/ or output/ resolve to Google Drive
    so they persist across sessions. All other paths (src/, config/, scripts/,
    files at the repo root) resolve relative to the cloned repo.
    """
    p = Path(relative_path)
    if is_colab() and p.parts and p.parts[0] in _DRIVE_PREFIXES:
        return drive_root() / p
    return project_root() / p


def ensure_dir(path: Path) -> Path:
    """Create directory (and parents) if it doesn't exist. Returns the path."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path
