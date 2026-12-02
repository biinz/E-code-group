"""Local Group AI: user-initiated, fast-forward-only updater."""
from contextlib import closing
from datetime import datetime
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REMOTE = "https://github.com/biinz/E-code-group.git"


def git(*args, check=True):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if check and p.returncode:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip()
                           or f"Git error: {args[0]} ({p.returncode})")
    return p


def out(*args):
    return git(*args).stdout.strip()


def database_backup():
    db = ROOT / "groups.db"
    if not db.exists():
        print("No groups.db yet; no database to back up.")
        return
    folder = ROOT / "backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    dest = folder / db.name
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True,
                                 timeout=10)) as source:
        with closing(sqlite3.connect(dest)) as target:
            source.backup(target)
            if target.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise RuntimeError("Database backup failed integrity check.")
    print(f"Database backup: {dest}")


def update():
    if Path(out("rev-parse", "--show-toplevel")).resolve() != ROOT:
        raise RuntimeError("Run this updater from the application Git root.")
    if out("symbolic-ref", "--short", "HEAD") != "main":
        raise RuntimeError("Current branch is not main; update stopped.")
    if out("remote", "get-url", "origin").lower().rstrip("/") != REMOTE.lower():
        raise RuntimeError("Unexpected origin URL; update stopped.")
    if out("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("Local tracked code has changes. Preserve them before updating.")
    with socket.socket() as sock:
        sock.settimeout(0.5)
        if sock.connect_ex(("127.0.0.1", 8765)) == 0:
            raise RuntimeError("Local Group AI or another service is running on port 8765. Close it first.")
    print("Checking GitHub for updates...", flush=True)
    git("fetch", "--no-tags", "origin", "main")
    current = out("rev-parse", "HEAD")
    target = out("rev-parse", "FETCH_HEAD")
    if current == target:
        print("Already up to date.")
        return
    if git("merge-base", "--is-ancestor", current, target, check=False).returncode:
        raise RuntimeError("Local and remote history diverge. No changes applied.")
    paths = git("ls-tree", "-r", "--name-only", "-z", target).stdout.split("\0")
    for path in paths:
        name = path.rsplit("/", 1)[-1].lower()
        if (name.endswith(".db") or ".db-" in name or ".sqlite" in name
                or name.startswith(".env") or path.lower().startswith("backups/")):
            raise RuntimeError("Remote version contains protected local data paths. Update stopped.")
    if out("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("Local code changed during fetch. Update stopped.")
    database_backup()
    print(f"Updating {current[:8]} -> {target[:8]}...", flush=True)
    result = git("merge", "--ff-only", "--no-overwrite-ignore", target)
    print(result.stdout.strip())
    print("Update successful. Run START.bat to open Local Group AI.")


if __name__ == "__main__":
    try:
        update()
    except (OSError, RuntimeError, sqlite3.Error) as exc:
        print(f"UPDATE STOPPED: {exc}", file=sys.stderr)
        sys.exit(1)
