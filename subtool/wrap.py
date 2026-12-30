import re

TAG_RE = re.compile(r"<[^>]*>|\{[^}]*\}")


def visible_len(s):
    return len(TAG_RE.sub("", s))


def wrap_lines(text, width=42):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        if cur and visible_len(cur) + 1 + visible_len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        lines.append(cur)
    return lines


def needs_wrap(text, width):
    return any(visible_len(line) > width for line in text.split("\n"))


def balance_two(words):
    # pick the break where the longer line is shortest, so lines look even
    best = None
    for i in range(1, len(words)):
        top, bottom = " ".join(words[:i]), " ".join(words[i:])
        score = (max(visible_len(top), visible_len(bottom)), visible_len(top) > visible_len(bottom))
        if best is None or score < best[0]:
            best = (score, [top, bottom])
    return best[1] if best else [" ".join(words)]


def _split_words(words, n):
    # cut words into n parts with about the same length
    total = sum(visible_len(w) + 1 for w in words)
    parts, cur, acc = [], [], 0
    for w in words:
        size = visible_len(w) + 1
        target = total * (len(parts) + 1) / n
        if cur and len(parts) < n - 1 and acc + size / 2 > target:
            parts.append(cur)
            cur = []
        cur.append(w)
        acc += size
    parts.append(cur)
    return parts


def _layout(words, width):
    lines = wrap_lines(" ".join(words), width)
    if len(lines) == 2:
        lines = balance_two(words)
        if any(visible_len(line) > width for line in lines):
            lines = wrap_lines(" ".join(words), width)
    return lines


def wrap_text(text, width=42, max_lines=2):
    """Returns list of chunks, each chunk is text with up to max_lines lines.
    Text is shared evenly, so there is no short tail in the last chunk"""
    words = text.split()
    if not words:
        return [text]
    n = -(-len(wrap_lines(text, width)) // max_lines)
    while True:
        layouts = [_layout(part, width) for part in _split_words(words, n)]
        if all(len(lines) <= max_lines for lines in layouts) or n >= len(words):
            return ["\n".join(lines) for lines in layouts]
        n += 1
