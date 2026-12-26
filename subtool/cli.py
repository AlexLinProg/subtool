import argparse
import sys

from .formats import dump, load_file, save_file
from .timecode import format_time


def cmd_convert(args):
    cues = load_file(args.input)
    if args.output:
        save_file(cues, args.output, args.to)
    else:
        sys.stdout.write(dump(cues, args.to or "srt"))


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

    i = sub.add_parser("info", help="short stats about a file")
    i.add_argument("input")
    i.set_defaults(func=cmd_info)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
