from itertools import combinations
from pathlib import Path
from .text_preprocessor import read_text_tokens, TextDecodeError, SUPPORTED_SUFFIXES

def jaccard_similarity(a: set, b: set) -> float:
    union = a | b
    if not union:
        return 1.0
    return len(a & b) / len(union)

def analyze_text_files(records):
    token_map, errors = {}, []
    for record in records:
        if record.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        try:
            token_map[str(record.path)] = read_text_tokens(record.path)
        except (TextDecodeError, OSError, ValueError) as exc:
            errors.append((str(record.path), str(exc)))
    return token_map, errors

def pairwise_similarities(token_map):
    scores = {}
    paths = sorted(token_map)
    for a, b in combinations(paths, 2):
        scores[(a, b)] = jaccard_similarity(token_map[a], token_map[b])
    return scores
