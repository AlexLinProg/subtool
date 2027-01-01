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


def decode(data, encoding=None):
    if encoding:
        return data.decode(encoding)
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        # old russian subs are often in windows-1251
        return data.decode("cp1251")


def load_file(path, encoding=None):
    text = decode(Path(path).read_bytes(), encoding)
    try:
        cues = parse(text, filename=str(path))
    except ValueError as e:
        raise ValueError(f"{path}: {e}") from None
    if not cues and text.strip():
        raise ValueError(f"{path}: no subtitles found, is it really srt or vtt?")
    return cues


def save_file(cues, path, fmt=None):
    fmt = fmt or detect_format("", str(path))
    Path(path).write_text(dump(cues, fmt), encoding="utf-8")
