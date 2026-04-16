"""Path helpers for the pipeline. All paths relative to project root."""

from pathlib import Path


def project_root() -> Path:
    """Return the repository root (parent of src/)."""
    return Path(__file__).resolve().parent.parent.parent


def resolve_path(relative_path: str) -> Path:
    """Join a relative path with the project root."""
    return project_root() / relative_path


def ensure_dir(path: Path) -> Path:
    """Create directory (and parents) if it doesn't exist. Returns the path."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path
