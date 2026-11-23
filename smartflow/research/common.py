from __future__ import annotations

import hashlib
import json
import re
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc(value: str | datetime) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)


def stamp(value: datetime | None = None) -> str:
    return utc(value or datetime.now(timezone.utc)).isoformat(timespec="seconds")


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(canonical(value) + b"\n")
    temporary.replace(path)


def readonly(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only=ON")
    return connection


def beneath(root: Path, relative: str) -> Path:
    if Path(relative).is_absolute():
        raise ValueError("absolute_evidence_path")
    result = (root / relative).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError("evidence_path_escape")
    return result


LABEL = r"\d{8}T\d{6}Z-[0-9a-f]{8}"


def prune(directory: Path, pattern: str, keep: int, protect: set[str]) -> list[str]:
    """Remove every labelled entry except the newest `keep` labels and `protect`.

    `pattern` must capture a fixed-format UTC label as group 1; labels sort by
    time. Entries sharing a label (a bundle directory and its zip) go together.
    """
    if keep < 1:
        raise ValueError("prune_keep_contract")
    groups: dict[str, list[Path]] = {}
    for path in directory.iterdir():
        match = re.fullmatch(pattern, path.name)
        if match and not path.is_symlink():
            groups.setdefault(match.group(1), []).append(path)
    removed = []
    for label in sorted(groups)[:-keep]:
        if label in protect:
            continue
        for path in groups[label]:
            shutil.rmtree(path) if path.is_dir() else path.unlink()
            removed.append(path.name)
    return sorted(removed)
