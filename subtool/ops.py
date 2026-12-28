from dataclasses import replace


def shift(cues, ms):
    out = []
    for c in cues:
        out.append(replace(c, start=c.start + ms, end=c.end + ms))
    return out
