import argparse
import sys
import os

# Import writer & reader with correct path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from writer.writer import write_custom_format
from reader.reader import read_file


def cmd_write(args):
    write_custom_format(args.csv_path, args.output_path)
    print(f"CSV converted successfully → {args.output_path}")


def cmd_read(args):
    cols = args.cols.split(",") if args.cols else None
    rows, data = read_file(args.file_path, cols)

    for i in range(rows):
        row_values = []
        for c in cols:
            v = data[c][i]
            row_values.append("" if v is None else str(v))
        print(", ".join(row_values))


def main():
    parser = argparse.ArgumentParser(description="Custom Columnar Format CLI")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- Write command
    write_cmd = subparsers.add_parser("write", help="Convert CSV to custom format")
    write_cmd.add_argument("csv_path", help="Path to input CSV")
    write_cmd.add_argument("output_path", help="Output .colfmt file")
    write_cmd.set_defaults(func=cmd_write)

    # --- Read command
    read_cmd = subparsers.add_parser("read", help="Read custom format file")
    read_cmd.add_argument("file_path", help="Input .colfmt file")
    read_cmd.add_argument("--cols", help="Comma-separated list of columns", required=True)
    read_cmd.set_defaults(func=cmd_read)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
