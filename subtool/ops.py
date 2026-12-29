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
