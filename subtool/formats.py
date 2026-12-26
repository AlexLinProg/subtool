from pathlib import Path

from .srt import parse_srt, write_srt
from .vtt import parse_vtt, write_vtt

READERS = {"srt": parse_srt, "vtt": parse_vtt}
WRITERS = {"srt": write_srt, "vtt": write_vtt}


def detect_format(text, filename=""):
    ext = Path(filename).suffix.lower().lstrip(".")
    if ext in READERS:
        return ext
    if text.lstrip("﻿").startswith("WEBVTT"):
        return "vtt"
    return "srt"


def parse(text, fmt=None, filename=""):
    fmt = fmt or detect_format(text, filename)
    return READERS[fmt](text)


def dump(cues, fmt):
    return WRITERS[fmt](cues)


def load_file(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    return parse(text, filename=str(path))


def save_file(cues, path, fmt=None):
    fmt = fmt or detect_format("", str(path))
    Path(path).write_text(dump(cues, fmt), encoding="utf-8")
