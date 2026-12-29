from dataclasses import replace


def shift(cues, ms):
    out = []
    for c in cues:
        start, end = c.start + ms, c.end + ms
        if end <= 0:
            continue  # moved before the video start
        out.append(replace(c, start=max(0, start), end=end))
    return out
