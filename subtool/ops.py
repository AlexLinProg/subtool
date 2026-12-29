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


def wrap(cues, width=42):
    from .wrap import needs_wrap, wrap_lines

    out = []
    for c in cues:
        if needs_wrap(c.text, width):
            c = replace(c, text="\n".join(wrap_lines(c.text, width)))
        out.append(c)
    return out
