"""Git service — manages bare repos for agent storage."""
import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional
from app.config import settings


class GitService:
    """Manages git bare repositories for agent code storage."""
    
    def __init__(self):
        self.repos_dir = Path(settings.REPOS_DIR)
        self.repos_dir.mkdir(parents=True, exist_ok=True)

    def repo_path(self, slug: str) -> Path:
        """Get repo path for a slug like 'username/agent-name'."""
        safe = slug.replace("/", "_")
        return self.repos_dir / f"{safe}.git"

    def init_repo(self, slug: str) -> Path:
        """Initialize a new bare git repo."""
        path = self.repo_path(slug)
        if path.exists():
            raise FileExistsError(f"Repo already exists: {slug}")
        path.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "init", "--bare", "--initial-branch=main", str(path)],
            capture_output=True, check=True
        )
        return path

    def fork_repo(self, source_slug: str, target_slug: str) -> Path:
        """Clone a repo as a fork (preserves git history)."""
        source = self.repo_path(source_slug)
        if not source.exists():
            raise FileNotFoundError(f"Source repo not found: {source_slug}")
        
        target = self.repo_path(target_slug)
        if target.exists():
            raise FileExistsError(f"Target repo already exists: {target_slug}")
        
        # Clone the bare repo (preserves all history)
        target.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--bare", str(source), str(target)],
            capture_output=True, check=True
        )
        
        # Ensure main branch exists
        result = subprocess.run(
            ["git", "symbolic-ref", "HEAD"],
            cwd=str(target), capture_output=True, text=True
        )
        if result.returncode != 0:
            subprocess.run(
                ["git", "symbolic-ref", "HEAD", "refs/heads/main"],
                cwd=str(target), capture_output=True, check=True
            )
        
        return target

    def delete_repo(self, slug: str):
        """Delete a repo."""
        path = self.repo_path(slug)
        if path.exists():
            shutil.rmtree(path)

    def repo_exists(self, slug: str) -> bool:
        return self.repo_path(slug).exists()

    def get_repo_size(self, slug: str) -> int:
        """Get repo size in bytes."""
        path = self.repo_path(slug)
        if not path.exists():
            return 0
        total = 0
        for dirpath, _, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                total += os.path.getsize(fp)
        return total

    def commit_files(self, slug: str, files: dict, message: str = "Update") -> str:
        """
        Commit files to a repo. Since it's bare, we use a temp working dir.
        files = {path: content, ...}
        Returns commit hash.
        """
        repo_path = self.repo_path(slug)
        if not repo_path.exists():
            self.init_repo(slug)
            repo_path = self.repo_path(slug)

        # Temp clone
        tmp_dir = self.repos_dir / f".tmp_{slug.replace('/', '_')}"
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)
        
        subprocess.run(
            ["git", "clone", str(repo_path), str(tmp_dir)],
            capture_output=True, check=True
        )

        # Init with initial commit if repo is empty (no HEAD)
        result = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=str(tmp_dir), capture_output=True
        )
        has_head = result.returncode == 0

        # Set local git identity
        subprocess.run(["git", "config", "user.email", "system@agentsrepos.com"], cwd=tmp_dir, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "AgentsRepos"], cwd=tmp_dir, capture_output=True, check=True)

        if not has_head:
            # Create initial empty commit on main branch
            subprocess.run(["git", "checkout", "-b", "main"], cwd=tmp_dir, capture_output=True)
            subprocess.run(["git", "commit", "--allow-empty", "-m", "Init"], cwd=tmp_dir, capture_output=True, check=True)
            subprocess.run(["git", "push", "origin", "main"], cwd=tmp_dir, capture_output=True, check=True)

        # Write files
        for rel_path, content in files.items():
            full_path = tmp_dir / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                full_path.write_bytes(content)
            else:
                full_path.write_text(content)

        # Commit (set local git identity first)
        subprocess.run(["git", "config", "user.email", "system@agentsrepos.com"], cwd=tmp_dir, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "AgentsRepos"], cwd=tmp_dir, capture_output=True, check=True)
        subprocess.run(["git", "add", "-A"], cwd=tmp_dir, capture_output=True, check=True)
        subprocess.run(
            ["git", "commit", "-m", message],
            cwd=tmp_dir, capture_output=True, check=True
        )
        subprocess.run(
            ["git", "push", "origin", "main"],
            cwd=tmp_dir, capture_output=True, check=True
        )

        # Get commit hash
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=tmp_dir, capture_output=True, text=True, check=True
        )
        commit_hash = result.stdout.strip()

        # Cleanup
        shutil.rmtree(tmp_dir)
        return commit_hash

    def read_file(self, slug: str, file_path: str) -> Optional[str]:
        """Read a file from repo."""
        repo_path = self.repo_path(slug)
        if not repo_path.exists():
            return None
        result = subprocess.run(
            ["git", "show", f"main:{file_path}"],
            cwd=str(repo_path), capture_output=True, text=True
        )
        if result.returncode != 0:
            return None
        return result.stdout

    def list_files(self, slug: str) -> list[str]:
        """List all files in repo."""
        repo_path = self.repo_path(slug)
        if not repo_path.exists():
            return []
        result = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", "main"],
            cwd=str(repo_path), capture_output=True, text=True
        )
        if result.returncode != 0:
            return []
        return [l for l in result.stdout.strip().split("\n") if l]

    def archive(self, slug: str, fmt: str = "tar") -> bytes:
        """Get repo as tar.gz archive."""
        repo_path = self.repo_path(slug)
        if not repo_path.exists():
            raise FileNotFoundError(f"Repo not found: {slug}")
        result = subprocess.run(
            ["git", "archive", "--format=tar", "main"],
            cwd=str(repo_path), capture_output=True, check=True
        )
        return result.stdout


git_service = GitService()
