import subprocess
from pathlib import Path
from urllib.parse import urlparse


def clone_github_module(github_url: str, target_dir: Path) -> Path:
    """
    Clone a GitHub repository and return the path to the selected NASSA module.

    Expected URL format:
    https://github.com/Archaeology-ABM/NASSA-modules/tree/main/2022-DAEMS-001
    """
    parsed = urlparse(github_url)
    parts = parsed.path.strip("/").split("/")

    if len(parts) < 5 or parts[2] != "tree":
        raise ValueError("Invalid GitHub module URL. Expected /tree/<branch>/<MODULE-ID>.")

    owner = parts[0]
    repo = parts[1]
    branch = parts[3]
    module_id = parts[4]

    repo_url = f"https://github.com/{owner}/{repo}.git"
    clone_dir = target_dir / repo

    subprocess.run(
        ["git", "clone", "--depth", "1", "--branch", branch, repo_url, str(clone_dir)],
        check=True,
        capture_output=True,
        text=True,
    )

    module_path = clone_dir / module_id

    if not module_path.exists():
        raise FileNotFoundError(f"Module folder not found: {module_id}")

    return module_path
