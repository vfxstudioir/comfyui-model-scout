"""Filesystem scanning and reporting. This module never changes scanned files."""
from __future__ import annotations

import hashlib
import os
from collections import defaultdict
from pathlib import Path
from typing import Any

MODEL_EXTENSIONS = {
    ".safetensors", ".ckpt", ".pt", ".pth", ".bin", ".gguf",
    ".onnx", ".pth", ".engine", ".tflite", ".model"
}


def _human_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"


def _sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def scan_models(root: str | Path, *, duplicates: bool = False,
                include_hidden: bool = False) -> dict[str, Any]:
    """Return a structured inventory of a ComfyUI models directory."""
    base = Path(root).expanduser()
    if not base.exists():
        raise FileNotFoundError(f"Directory does not exist: {base}")
    if not base.is_dir():
        raise NotADirectoryError(f"Not a directory: {base}")

    folder_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"files": 0, "bytes": 0, "extensions": defaultdict(int)}
    )
    files: list[dict[str, Any]] = []
    empty_dirs: list[str] = []
    errors: list[dict[str, str]] = []
    hashes: dict[str, list[str]] = defaultdict(list)

    for current, dirnames, filenames in os.walk(base, followlinks=False):
        current_path = Path(current)
        if not include_hidden:
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            filenames = [f for f in filenames if not f.startswith(".")]
        dirnames[:] = [d for d in dirnames if not (current_path / d).is_symlink()]

        relative_dir = current_path.relative_to(base).as_posix()
        folder_name = relative_dir if relative_dir != "." else "(root)"
        visible_files = []
        for filename in filenames:
            path = current_path / filename
            if path.is_symlink() or not path.is_file():
                continue
            visible_files.append(path)

        if not visible_files and not dirnames:
            empty_dirs.append(folder_name)

        for path in visible_files:
            try:
                stat = path.stat()
                size = stat.st_size
                rel = path.relative_to(base).as_posix()
                ext = path.suffix.lower() or "(no extension)"
                bucket = folder_stats[folder_name]
                bucket["files"] += 1
                bucket["bytes"] += size
                bucket["extensions"][ext] += 1
                item = {"path": rel, "name": path.name, "folder": folder_name,
                        "extension": ext, "bytes": size}
                files.append(item)
                if duplicates:
                    hashes[_sha256(path)].append(rel)
            except OSError as exc:
                errors.append({"path": str(path), "error": str(exc)})

    folders = []
    for name, stats in sorted(folder_stats.items()):
        folders.append({
            "name": name,
            "files": stats["files"],
            "bytes": stats["bytes"],
            "size": _human_size(stats["bytes"]),
            "extensions": dict(sorted(stats["extensions"].items()))
        })

    duplicate_groups = [
        {"sha256": digest, "files": sorted(paths)}
        for digest, paths in sorted(hashes.items()) if len(paths) > 1
    ]

    total_bytes = sum(item["bytes"] for item in files)
    return {
        "root": str(base.resolve()),
        "summary": {
            "files": len(files),
            "bytes": total_bytes,
            "size": _human_size(total_bytes),
            "folders": len(folders),
            "empty_directories": len(empty_dirs),
            "duplicate_groups": len(duplicate_groups),
        },
        "folders": folders,
        "files": sorted(files, key=lambda item: item["path"].lower()),
        "empty_directories": sorted(empty_dirs),
        "duplicate_groups": duplicate_groups,
        "errors": errors,
    }
