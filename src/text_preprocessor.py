import re
from pathlib import Path
from typing import Set

SUPPORTED_SUFFIXES = {".txt", ".md", ".py"}
TOKEN_PATTERN = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)


class TextDecodeError(ValueError):
    pass


def tokenize(text: str) -> Set[str]:
    """Unicode-aware word tokens; case-fold handles Persian/English consistently."""
    return {match.group(0).casefold() for match in TOKEN_PATTERN.finditer(text)}


def read_text_tokens(path: str | Path) -> Set[str]:
    path = Path(path)
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError(f"Unsupported text extension: {path.suffix}")
    try:
        return tokenize(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as exc:
        raise TextDecodeError(f"Invalid UTF-8: {path}") from exc
    except OSError as exc:
        raise OSError(f"Cannot read text file {path}: {exc}") from exc
