def merge(intervals):
    """Merge (start, end) pairs that overlap or touch, sorted by start.

    The input may be in any order and is not modified.
    """
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged
