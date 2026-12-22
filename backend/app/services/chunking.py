"""Character-based provisional token estimate and ordered overlapping chunks."""


def estimate_tokens(text: str) -> int:
    return len(text) // 3


def chunk_text(text: str, size: int = 400, overlap: int = 50) -> list[str]:
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise ValueError("size must be a positive integer")
    if (
        not isinstance(overlap, int)
        or isinstance(overlap, bool)
        or not 0 <= overlap < size
    ):
        raise ValueError("overlap must be nonnegative and smaller than size")
    if not text:
        return []
    limit = size * 3
    overlap_chars = overlap * 3
    result = []
    start = 0
    while start < len(text):
        end = min(start + limit, len(text))
        if end < len(text):
            # Only use a boundary if it leaves enough room to advance after overlap.
            minimum = start + overlap_chars + 1
            paragraph = text.rfind("\n\n", minimum, end)
            if paragraph >= minimum:
                end = paragraph + 2
            else:
                boundary = max(
                    text.rfind("\n", minimum, end), text.rfind(" ", minimum, end)
                )
                if boundary >= minimum:
                    end = boundary + 1
        result.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap_chars
    return result
