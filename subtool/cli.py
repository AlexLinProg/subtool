import argparse
import re
import sys

from .formats import detect_format, dump, load_file, save_file
from .ops import shift
from .timecode import format_time, parse_offset


def cmd_convert(args):
    cues = load_file(args.input)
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
    cues = load_file(args.input)
    write_out(shift(cues, parse_offset(args.offset)), args)


def cmd_info(args):
    cues = load_file(args.input)
    if not cues:
        print("no cues")
        return
    longest = max((len(line) for c in cues for line in c.lines), default=0)
    overlaps = sum(1 for a, b in zip(cues, cues[1:]) if b.start < a.end)
    print(f"cues:     {len(cues)}")
    print(f"first:    {format_time(cues[0].start)}")
    print(f"last end: {format_time(max(c.end for c in cues))}")
    print(f"longest line: {longest} chars")
    print(f"overlaps: {overlaps}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="subtool", description="fix srt/vtt subtitles")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("convert", help="srt to vtt and back")
    c.add_argument("input")
    c.add_argument("-o", "--output")
    c.add_argument("--to", choices=["srt", "vtt"])
    c.set_defaults(func=cmd_convert)

    s = sub.add_parser("shift", help="move all cues by N ms")
    s.add_argument("input")
    s.add_argument("offset", help="like 1.5s, -200ms, 2m or 00:00:01,500")
    s.add_argument("-o", "--output")
    s.set_defaults(func=cmd_shift)
    # so "-1.5s" is read as a value and not as an option
    s._negative_number_matcher = re.compile(r"^-\d")

    i = sub.add_parser("info", help="short stats about a file")
    i.add_argument("input")
    i.set_defaults(func=cmd_info)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
