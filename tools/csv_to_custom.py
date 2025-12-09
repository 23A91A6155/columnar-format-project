import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from writer.writer import write_custom_format

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python csv_to_custom.py <input.csv> <output.colfmt>")
        sys.exit(1)

    input_csv = sys.argv[1]
    output_colfmt = sys.argv[2]

    write_custom_format(input_csv, output_colfmt)
    print(f"CSV converted successfully → {output_colfmt}")
