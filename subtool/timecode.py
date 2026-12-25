import re

_TIME_RE = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{1,2})[,.](\d{1,3})$")


def parse_time(s):
    """'00:01:02,500' or '01:02.500' -> milliseconds"""
    m = _TIME_RE.match(s.strip())
    if not m:
        raise ValueError(f"bad timecode: {s!r}")
    h, mnt, sec, frac = m.groups()
    ms = int(frac.ljust(3, "0"))
    return ((int(h or 0) * 60 + int(mnt)) * 60 + int(sec)) * 1000 + ms


def format_time(ms, sep=","):
    ms = max(0, int(round(ms)))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{sep}{ms:03}"
