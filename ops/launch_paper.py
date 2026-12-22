"""Installed release entry point. Start via the installer with Python isolated mode."""
import hashlib
import json
import sys
from pathlib import Path


def main():
    release = Path(__file__).resolve().parents[1]
    folder = release.parents[1]
    manifest = (release / "paper-release.json").read_bytes()
    mode, expected = sys.argv[1:]
    if not sys.flags.isolated or hashlib.sha256(manifest).hexdigest() != expected:
        raise SystemExit(3)
    bundle = json.loads(manifest)
    if release.name != bundle["commit"] or release.parent.name != "releases":
        raise SystemExit(4)
    for name, value in bundle["files"].items():
        if hashlib.sha256((release / name).read_bytes()).hexdigest() != value:
            raise SystemExit(5)
    sys.path.insert(0, str(release))
    from ops.paper_auto import reason, resume, run
    from ops.paper_prices import setup
    root = folder / "paper"
    if mode == "verify":
        print("Verified release", release.name, "prior receipts", resume(root)["number"])
        return 0
    if mode == "setup":
        try:
            if not setup(root):
                return 1
        except (Exception, KeyboardInterrupt) as exc:
            print("Setup incomplete.", reason(exc), "No new key activated.")
            return 2
        try:
            result = run(root, folder.parent / "gateway", release.name)
            print("Paper study checked." if not result else "Check paper/auto/heartbeat.json and status.json.")
        except OSError:
            print("Worker busy or unavailable. The next scheduled run will retry.")
        return 0
    if mode == "run":
        return run(root, folder.parent / "gateway", release.name)
    raise SystemExit(6)


if __name__ == "__main__":
    raise SystemExit(main())
