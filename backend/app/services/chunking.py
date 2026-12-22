"""Ordered overlapping chunks using a replaceable token estimator."""


def estimate_tokens(text: str) -> int:
    """Estimate tokens provisionally; not a model-specific tokenizer."""
    return len(text) // 3


def _longest_prefix(text: str, start: int, maximum: int) -> int:
    """Find a fitting prefix, assuming token counts grow with prefix length."""
    remaining = len(text) - start
    low, high = 0, 1
    while high < remaining and estimate_tokens(text[start : start + high]) <= maximum:
        low = high
        high = min(high * 2, remaining)
    while low < high:
        middle = (low + high + 1) // 2
        if estimate_tokens(text[start : start + middle]) <= maximum:
            low = middle
        else:
            high = middle - 1
    return low


def _overlap_start(text: str, maximum: int) -> int:
    """Find a fitting suffix, assuming token counts grow with suffix length."""
    if maximum == 0:
        return len(text)
    low, high = 0, len(text)
    while low < high:
        middle = (low + high) // 2
        if estimate_tokens(text[middle:]) <= maximum:
            high = middle
        else:
            low = middle + 1
    measured = estimate_tokens(text[low:])
    left, right = low, len(text)
    while left < right:
        middle = (left + right + 1) // 2
        if estimate_tokens(text[middle:]) == measured:
            left = middle
        else:
            right = middle - 1
    return left


def chunk_text(text: str, size: int = 400, overlap: int = 50) -> list[str]:
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise ValueError("size must be a positive integer")
    if (
        not isinstance(overlap, int)
        or isinstance(overlap, bool)
        or not 0 <= overlap < size
    ):
        raise ValueError("overlap must be nonnegative and smaller than size")
    result = []
    start = 0
    while start < len(text):
        length = _longest_prefix(text, start, size)
        if length == 0:
            raise ValueError("a single character exceeds the token limit")
        end = start + length
        if end < len(text):
            # Keep a natural boundary only when it leaves room for forward progress.
            candidate = text.rfind("\n\n", start + 1, end)
            boundary_end = candidate + 2 if candidate >= 0 else 0
            if not boundary_end:
                candidate = max(
                    text.rfind("\n", start + 1, end),
                    text.rfind(" ", start + 1, end),
                )
                boundary_end = candidate + 1 if candidate >= 0 else 0
            if boundary_end and estimate_tokens(text[start:boundary_end]) > overlap:
                end = boundary_end
        chunk = text[start:end]
        result.append(chunk)
        if end == len(text):
            break
        next_start = start + _overlap_start(chunk, overlap)
        # Estimators with coarse granularity may count the whole chunk as overlap.
        start = max(start + 1, next_start)
    return result
