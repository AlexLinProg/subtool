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
