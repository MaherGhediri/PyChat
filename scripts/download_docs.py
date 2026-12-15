"""
Download Python documentation from GitHub.

This script downloads Python 3.9 and 3.12 documentation from the official
Python GitHub repository (cpython) using the Doc/ folder.

Usage:
    python scripts/download_docs.py
"""

import subprocess
import sys
from pathlib import Path

# Add parent directory to path so src can be imported
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import RAW_DATA_DIR, settings


def clone_repo(branch: str, target_dir: Path) -> None:
    """Clone a specific branch of the Python cpython repository."""
    if target_dir.exists():
        print(f"Already downloaded: {target_dir}")
        return

    print(f"Cloning Python {branch} docs to {target_dir}...")
    target_dir.parent.mkdir(parents=True, exist_ok=True)

    # Use --depth 1 and --single-branch to minimize download size
    # We only need the Doc/ folder
    subprocess.run(
        [
            "git",
            "clone",
            "--depth",
            "1",
            "--single-branch",
            "--branch",
            branch,
            "https://github.com/python/cpython.git",
            str(target_dir),
        ],
        check=True,
    )
    print(f"Successfully cloned to {target_dir}")


def download_docs() -> None:
    """Download Python 3.9 and 3.12 documentation."""
    print("Starting Python documentation download...")

    for version in settings.python_versions:
        # Map version to git branch
        branch = f"{version}"
        target_dir = RAW_DATA_DIR / f"cpython-{version}"

        clone_repo(branch, target_dir)

        # Verify the Doc/ folder exists
        doc_folder = target_dir / "Doc"
        if not doc_folder.exists():
            print(f"ERROR: Doc/ folder not found in {target_dir}")
            sys.exit(1)

        print(f"Python {version} docs downloaded to {doc_folder}")

    print("\nDownload complete!")
    print(f"Documentation is in: {RAW_DATA_DIR}")


if __name__ == "__main__":
    download_docs()
