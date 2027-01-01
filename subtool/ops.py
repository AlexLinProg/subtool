import re
from dataclasses import replace


def _map(cues, fn):
    out = []
    for c in cues:
        start, end = round(fn(c.start)), round(fn(c.end))
        if end <= 0:
            continue  # moved before the video start
        out.append(replace(c, start=max(0, start), end=end))
    return out


def shift(cues, ms):
    return _map(cues, lambda t: t + ms)


def stretch(cues, factor, anchor=0):
    """factor > 1 makes it slower. anchor is the time (ms) that stays in place"""
    if factor <= 0:
        raise ValueError("factor must be > 0")
    return _map(cues, lambda t: anchor + (t - anchor) * factor)


def sync(cues, a_old, a_new, b_old, b_new):
    """Linear fix from two points: time a_old should be a_new, b_old should be b_new"""
    if a_old == b_old:
        raise ValueError("need two different points")
    k = (b_new - a_new) / (b_old - a_old)
    if k <= 0:
        raise ValueError("points are in wrong order")
    return _map(cues, lambda t: a_new + (t - a_old) * k)


def wrap(cues, width=42, max_lines=2):
    """Breaks long lines. If text still doesn't fit in max_lines,
    the cue is split into several and its time is shared by text length"""
    from .wrap import needs_wrap, visible_len, wrap_text

    out = []
    for c in cues:
        if not needs_wrap(c.text, width) and len(c.lines) <= max_lines:
            out.append(c)
            continue
        text, tag = c.text, None
        m = re.fullmatch(r"<([ibu])>(.*)</\1>", text, re.S)
        if m and "<" not in m.group(2):
            # whole cue is italic, keep it italic in every part
            tag, text = m.group(1), m.group(2)
        chunks = wrap_text(text, width, max_lines)
        if tag:
            chunks = [f"<{tag}>{ch}</{tag}>" for ch in chunks]
        if len(chunks) == 1:
            out.append(replace(c, text=chunks[0]))
            continue
        total = sum(visible_len(ch) for ch in chunks) or 1
        t = c.start
        for i, ch in enumerate(chunks):
            end = c.end if i == len(chunks) - 1 else round(t + c.duration * visible_len(ch) / total)
            out.append(replace(c, start=t, end=end, text=ch, ident=""))
            t = end
    return out


def join(parts, offsets=None, gap=0):
    """parts - list of cue lists.
    offsets - where each part starts in the full video (ms).
    Without offsets each part goes right after the last cue of the previous one + gap"""
    out = []
    pos = 0
    for i, cues in enumerate(parts):
        if offsets is not None:
            pos = offsets[i]
        moved = shift(cues, pos)
        out.extend(moved)
        if moved:
            pos = max(c.end for c in moved) + gap
    out.sort(key=lambda c: (c.start, c.end))
    return out


def fix(cues, min_gap=0):
    """Sort cues, drop empty ones and cut overlaps so the next cue
    starts min_gap ms after the previous one ends"""
    cues = sorted((c for c in cues if c.text.strip() and c.end > c.start),
                  key=lambda c: (c.start, c.end))
    out = []
    for i, c in enumerate(cues):
        if i + 1 < len(cues):
            limit = cues[i + 1].start - min_gap
            if c.end > limit and limit > c.start:
                c = replace(c, end=limit)
        out.append(c)
    return out
