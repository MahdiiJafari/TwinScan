from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple


@dataclass(frozen=True)
class FileRecord:
    path: Path
    name: str
    size: int
    suffix: str


@dataclass
class ScanResult:
    files: List[FileRecord]
    errors: List[Tuple[str, str]]


def scan_directory(
    root: str | Path, max_files: int = 200, max_file_size: int = 5 * 1024 * 1024
) -> ScanResult:
    """Recursively scan regular files without following directory symlinks."""
    base = Path(root)
    if not base.exists() or not base.is_dir():
        raise ValueError(f"Not a readable directory: {base}")
    records, errors = [], []
    seen = set()
    try:
        for current, dirs, names in __import__("os").walk(
            base, topdown=True, followlinks=False
        ):
            current_path = Path(current)
            kept_dirs = []
            for dirname in dirs:
                candidate = current_path / dirname
                try:
                    if candidate.is_symlink():
                        errors.append(
                            (str(candidate), "Symbolic-link directory skipped")
                        )
                    else:
                        kept_dirs.append(dirname)
                except OSError as exc:
                    errors.append((str(candidate), str(exc)))
            dirs[:] = kept_dirs
            for name in names:
                path = current_path / name
                try:
                    if path.is_symlink():
                        errors.append((str(path), "Symbolic link skipped"))
                        continue
                    if not path.is_file():
                        continue
                    stat = path.stat()
                    identity = (stat.st_dev, stat.st_ino)
                    if identity in seen:
                        continue
                    seen.add(identity)
                    if stat.st_size > max_file_size:
                        errors.append(
                            (str(path), f"Skipped: exceeds {max_file_size} bytes")
                        )
                        continue
                    records.append(
                        FileRecord(path, path.name, stat.st_size, path.suffix.lower())
                    )
                    if len(records) >= max_files:
                        errors.append((str(base), f"File limit reached ({max_files})"))
                        return ScanResult(records, errors)
                except (OSError, PermissionError) as exc:
                    errors.append((str(path), f"Access error: {exc}"))
    except OSError as exc:
        errors.append((str(base), f"Directory traversal error: {exc}"))
    return ScanResult(records, errors)
