import re

from .cue import Cue
from .timecode import format_time, parse_time

TIMING_RE = re.compile(r"^\s*(\S+)\s+-->\s+(\S+)(.*)$")


def _blocks(text):
    # yields (first line number, lines)
    block, start = [], 0
    for num, line in enumerate(text.splitlines(), 1):
        if line.strip():
            if not block:
                start = num
            block.append(line.rstrip())
        elif block:
            yield start, block
            block = []
    if block:
        yield start, block


def parse_vtt(text):
    if text.startswith("﻿"):
        text = text[1:]
    if not text.startswith("WEBVTT"):
        raise ValueError("not a WebVTT file (no WEBVTT header)")
    cues = []
    blocks = _blocks(text)
    next(blocks)  # header
    for num, block in blocks:
        first = block[0]
        if first.startswith(("NOTE", "STYLE", "REGION")):
            continue
        ident = ""
        if "-->" not in first:
            ident = first
            block = block[1:]
            num += 1
            if not block:
                continue
        m = TIMING_RE.match(block[0])
        if not m:
            continue
        try:
            start, end = parse_time(m.group(1)), parse_time(m.group(2))
        except ValueError as e:
            raise ValueError(f"line {num}: {e}") from None
        cues.append(Cue(start, end, "\n".join(block[1:]), ident, m.group(3).strip()))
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
