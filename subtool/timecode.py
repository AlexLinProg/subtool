import re

_TIME_RE = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{1,2})(?:[,.](\d{1,3}))?$")


def parse_time(s):
    """'00:01:02,500' or '01:02.500' -> milliseconds"""
    m = _TIME_RE.match(s.strip())
    if not m:
        raise ValueError(f"bad timecode: {s!r}")
    h, mnt, sec, frac = m.groups()
    ms = int((frac or "0").ljust(3, "0"))
    return ((int(h or 0) * 60 + int(mnt)) * 60 + int(sec)) * 1000 + ms


def format_time(ms, sep=","):
    ms = max(0, int(round(ms)))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{sep}{ms:03}"


_OFFSET_RE = re.compile(r"^([+-])?(\d+(?:\.\d+)?)(ms|s|m)?$")


def parse_offset(s):
    """'+1.5s', '-200ms', '2m', '-00:00:01,500' -> ms (int)"""
    s = s.strip().replace(" ", "")
    m = _OFFSET_RE.match(s)
    if m:
        sign, num, unit = m.groups()
        mult = {"ms": 1, "s": 1000, "m": 60_000, None: 1}[unit]
        ms = round(float(num) * mult)
        return -ms if sign == "-" else ms
    sign = -1 if s.startswith("-") else 1
    try:
        return sign * parse_time(s.lstrip("+-"))
    except ValueError:
        raise ValueError(f"bad time {s!r}, use 1.5s, -200ms or 00:00:01,500") from None
