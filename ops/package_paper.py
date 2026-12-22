"""Stage the selected committed paper worker only. No repository or credential copying."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

FILES = [f"ops/{name}.py" for name in ("paper_auto", "paper_study", "paper_identity", "paper_prices",
         "launch_paper", "signal_backtest", "signal_paper", "review_signals")] + [
    f"smartflow/research/{name}.py" for name in ("__init__", "common", "store", "snapshots", "evidence",
                                                "company", "insider", "prices")] + ["smartflow/__init__.py"]


def package():
    project = Path(__file__).resolve().parents[1]
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=project)

    commit = git("rev-parse", "HEAD").decode().strip()
    if not re.fullmatch("[0-9a-f]{40}", commit) or git("status", "--porcelain", "--", *FILES,
                                                        "ops/install_paper.ps1", "ops/package_paper.py"):
        raise ValueError("commit_clean_worker_before_install")
    destination = project / "data/research-prototype/performance/releases" / commit
    destination.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name in FILES + ["ops/__init__.py"]:
        data = b"" if name == "ops/__init__.py" else git("show", commit + ":" + name)
        path = destination / name
        path.parent.mkdir(exist_ok=True, parents=True)
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(data)
        if path.read_bytes() != data:
            raise ValueError("existing_release_differs")
        hashes[name] = hashlib.sha256(data).hexdigest()
    raw = json.dumps({"commit": commit, "files": hashes}, sort_keys=True).encode()
    path = destination / "paper-release.json"
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(raw)
    checksum = hashlib.sha256(raw).hexdigest()
    subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(destination / "ops/launch_paper.py"),
                    "verify", checksum], check=True)
    print("Manifest", checksum)


if __name__ == "__main__":
    package()
