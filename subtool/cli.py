import argparse
import re
import sys

from .formats import detect_format, dump, load_file, save_file
from .ops import fix, join, shift, stretch, sync, wrap
from .timecode import format_time, parse_offset
from .wrap import visible_len


def cmd_convert(args):
    cues = load_file(args.input, args.encoding)
    if args.output:
        save_file(cues, args.output, args.to)
    else:
        sys.stdout.write(dump(cues, args.to or "srt"))


def write_out(cues, args):
    fmt = getattr(args, "to", None) or detect_format("", args.input)
    if args.output:
        save_file(cues, args.output, getattr(args, "to", None))
    else:
        sys.stdout.write(dump(cues, fmt))


def cmd_shift(args):
    cues = load_file(args.input, args.encoding)
    write_out(shift(cues, parse_offset(args.offset)), args)


def parse_factor(s):
    # "1.04" or "23.976:25" (fps the subs were made for : fps of the video)
    try:
        if ":" in s:
            a, b = s.split(":", 1)
            return float(a) / float(b)
        return float(s)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"bad factor {s!r}, use 1.04 or 23.976:25") from None


def cmd_stretch(args):
    cues = load_file(args.input, args.encoding)
    anchor = parse_offset(args.anchor) if args.anchor else 0
    write_out(stretch(cues, parse_factor(args.factor), anchor), args)


def parse_point(s, cues):
    # "12=00:01:05,000" - cue #12 should start from 00:01:05
    # "00:01:02,000=00:01:05,000" - this time should become that time
    old, sep, new = s.partition("=")
    if not sep:
        raise ValueError(f"point should look like 12=00:01:05,000, got {s!r}")
    if old.strip().isdigit():
        n = int(old)
        if not 1 <= n <= len(cues):
            raise ValueError(f"no cue #{n}, file has {len(cues)}")
        old_ms = cues[n - 1].start
    else:
        old_ms = parse_offset(old)
    return old_ms, parse_offset(new)


def cmd_sync(args):
    cues = load_file(args.input, args.encoding)
    a = parse_point(args.first, cues)
    b = parse_point(args.second, cues)
    write_out(sync(cues, a[0], a[1], b[0], b[1]), args)


def cmd_wrap(args):
    cues = load_file(args.input, args.encoding)
    write_out(wrap(cues, args.width, args.lines), args)


def cmd_join(args):
    parts = [load_file(f, args.encoding) for f in args.inputs]
    offsets = None
    if args.keep:
        offsets = [0] * len(parts)
    elif args.offset:
        offsets = [parse_offset(o) for o in args.offset]
        if len(offsets) == len(parts) - 1:
            offsets.insert(0, 0)  # first part starts from 0
        if len(offsets) != len(parts):
            raise ValueError(f"got {len(args.offset)} offsets for {len(parts)} files")
    cues = join(parts, offsets, parse_offset(args.gap))
    args.input = args.inputs[0]
    write_out(cues, args)


def cmd_fix(args):
    cues = load_file(args.input, args.encoding)
    write_out(fix(cues, parse_offset(args.gap)), args)


def cmd_info(args):
    cues = load_file(args.input, args.encoding)
    if not cues:
        print("no cues")
        return
    ordered = sorted(cues, key=lambda c: c.start)
    longest = max((visible_len(line) for c in cues for line in c.lines), default=0)
    overlaps = sum(1 for a, b in zip(ordered, ordered[1:]) if b.start < a.end)
    print(f"cues:     {len(cues)}")
    print(f"first:    {format_time(ordered[0].start)}")
    print(f"last end: {format_time(max(c.end for c in cues))}")
    print(f"longest line: {longest} chars")
    print(f"overlaps: {overlaps}")
    if ordered != cues:
        print("cues are not in order (subtool fix will sort them)")


def main(argv=None):
    p = argparse.ArgumentParser(prog="subtool", description="fix srt/vtt subtitles")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--encoding", help="input encoding, by default utf-8 or cp1251")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("convert", parents=[common], help="srt to vtt and back")
    c.add_argument("input")
    c.add_argument("-o", "--output")
    c.add_argument("--to", choices=["srt", "vtt"])
    c.set_defaults(func=cmd_convert)

    s = sub.add_parser("shift", parents=[common], help="move all cues by N ms")
    s.add_argument("input")
    s.add_argument("offset", help="like 1.5s, -200ms, 2m or 00:00:01,500")
    s.add_argument("-o", "--output")
    s.set_defaults(func=cmd_shift)
    # so "-1.5s" is read as a value and not as an option
    s._negative_number_matcher = re.compile(r"^-\d")

    st = sub.add_parser("stretch", parents=[common], help="multiply all times by a factor")
    st.add_argument("input")
    st.add_argument("factor", help="like 1.04 or fps pair 23.976:25")
    st.add_argument("--anchor", help="time that stays in place, default 0")
    st.add_argument("-o", "--output")
    st.set_defaults(func=cmd_stretch)

    sy = sub.add_parser("sync", parents=[common], help="fix timing by two known points")
    sy.add_argument("input")
    sy.add_argument("first", help="cue number or time = correct time, like 3=00:00:12,000")
    sy.add_argument("second", help="same for a cue near the end")
    sy.add_argument("-o", "--output")
    sy.set_defaults(func=cmd_sync)

    w = sub.add_parser("wrap", parents=[common], help="break long lines")
    w.add_argument("input")
    w.add_argument("-w", "--width", type=int, default=42, help="max chars in a line (42)")
    w.add_argument("-l", "--lines", type=int, default=2, help="max lines in a cue (2)")
    w.add_argument("-o", "--output")
    w.set_defaults(func=cmd_wrap)

    j = sub.add_parser("join", parents=[common], help="glue several parts into one file")
    j.add_argument("inputs", nargs="+")
    j.add_argument("--offset", action="append",
                   help="start of each part in the full video, repeat for every file")
    j.add_argument("--gap", default="0", help="pause between parts if no --offset given")
    j.add_argument("--keep", action="store_true", help="don't move anything, just merge")
    j.add_argument("-o", "--output")
    j.set_defaults(func=cmd_join)

    f = sub.add_parser("fix", parents=[common], help="sort, drop empty cues, cut overlaps")
    f.add_argument("input")
    f.add_argument("--gap", default="0", help="min pause between cues, like 80ms")
    f.add_argument("-o", "--output")
    f.set_defaults(func=cmd_fix)

    i = sub.add_parser("info", parents=[common], help="short stats about a file")
    i.add_argument("input")
    i.set_defaults(func=cmd_info)

    args = p.parse_args(argv)
    try:
        args.func(args)
    except OSError as e:
        print(f"subtool: error: {e.filename}: {e.strerror}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"subtool: error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
