import re

from .cue import Cue
from .timecode import format_time, parse_time

TIMING_RE = re.compile(r"^\s*(\S+)\s*-->\s*(\S+)")


def parse_srt(text):
    cues = []
    cur = None
    buf = []
    for num, line in enumerate(text.splitlines(), 1):
        m = TIMING_RE.match(line)
        if m:
            ident = ""
            if buf and buf[-1].strip().isdigit():
                ident = buf.pop().strip()
            if cur:
                cur.text = "\n".join(buf).strip("\n")
                cues.append(cur)
            try:
                cur = Cue(parse_time(m.group(1)), parse_time(m.group(2)), "", ident)
            except ValueError as e:
                raise ValueError(f"line {num}: {e}") from None
            buf = []
        elif cur is not None:
            buf.append(line.rstrip())
    if cur:
        cur.text = "\n".join(buf).strip("\n")
        cues.append(cur)
    return cues


def write_srt(cues):
    out = []
    for i, c in enumerate(cues, 1):
        out.append(str(i))
        out.append(f"{format_time(c.start)} --> {format_time(c.end)}")
        out.append(c.text)
        out.append("")
    return "\n".join(out)
