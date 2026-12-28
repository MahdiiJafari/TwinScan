import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Iterable
from .scanner import FileRecord

def sha256_file(path: str | Path, chunk_size: int = 65536) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()

def byte_identical(path_a: str | Path, path_b: str | Path,
                   chunk_size: int = 65536) -> bool:
    try:
        with open(path_a, "rb") as a, open(path_b, "rb") as b:
            while True:
                ca, cb = a.read(chunk_size), b.read(chunk_size)
                if ca != cb:
                    return False
                if not ca:
                    return True
    except OSError:
        return False

def find_exact_duplicates(records: Iterable[FileRecord]):
    """Size -> SHA-256 -> byte comparison; returns groups of FileRecord."""
    by_size = defaultdict(list)
    for record in records:
        by_size[record.size].append(record)
    groups = []
    for same_size in by_size.values():
        if len(same_size) < 2:
            continue
        by_hash = defaultdict(list)
        for record in same_size:
            try:
                by_hash[sha256_file(record.path)].append(record)
            except OSError:
                continue
        for digest, candidates in by_hash.items():
            if len(candidates) < 2:
                continue
            remaining = list(candidates)
            while remaining:
                first = remaining.pop(0)
                group = [first]
                keep = []
                for other in remaining:
                    if byte_identical(first.path, other.path):
                        group.append(other)
                    else:
                        keep.append(other)
                remaining = keep
                if len(group) > 1:
                    groups.append({"sha256": digest, "files": group,
                                   "size": first.size})
    return groups
