import re

from .cue import Cue
from .timecode import format_time, parse_time

TIMING_RE = re.compile(r"^\s*(\S+)\s+-->\s+(\S+)(.*)$")


def _blocks(text):
    block = []
    for line in text.splitlines():
        if line.strip():
            block.append(line.rstrip())
        elif block:
            yield block
            block = []
    if block:
        yield block


def parse_vtt(text):
    if text.startswith("﻿"):
        text = text[1:]
    if not text.startswith("WEBVTT"):
        raise ValueError("not a WebVTT file (no WEBVTT header)")
    cues = []
    blocks = _blocks(text)
    next(blocks)  # header
    for block in blocks:
        first = block[0]
        if first.startswith(("NOTE", "STYLE", "REGION")):
            continue
        ident = ""
        if "-->" not in first:
            ident = first
            block = block[1:]
            if not block:
                continue
        m = TIMING_RE.match(block[0])
        if not m:
            continue
        cues.append(Cue(
            parse_time(m.group(1)),
            parse_time(m.group(2)),
            "\n".join(block[1:]),
            ident,
            m.group(3).strip(),
        ))
    return cues


def write_vtt(cues):
    out = ["WEBVTT", ""]
    for c in cues:
        if c.ident and not c.ident.isdigit():
            out.append(c.ident)
        timing = f"{format_time(c.start, '.')} --> {format_time(c.end, '.')}"
        if c.settings:
            timing += " " + c.settings
        out.append(timing)
        out.append(c.text)
        out.append("")
    return "\n".join(out)
