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
        chunks = wrap_text(c.text, width, max_lines)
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
