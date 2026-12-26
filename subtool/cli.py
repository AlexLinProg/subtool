import argparse
import sys

from .formats import dump, load_file, save_file


def cmd_convert(args):
    cues = load_file(args.input)
    if args.output:
        save_file(cues, args.output, args.to)
    else:
        sys.stdout.write(dump(cues, args.to or "srt"))


def main(argv=None):
    p = argparse.ArgumentParser(prog="subtool", description="fix srt/vtt subtitles")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("convert", help="srt to vtt and back")
    c.add_argument("input")
    c.add_argument("-o", "--output")
    c.add_argument("--to", choices=["srt", "vtt"])
    c.set_defaults(func=cmd_convert)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
