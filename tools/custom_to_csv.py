import sys
import os
import csv

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from reader.reader import read_file

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python custom_to_csv.py <input.colfmt> <output.csv>")
        sys.exit(1)

    input_colfmt = sys.argv[1]
    output_csv = sys.argv[2]

    # Read ALL columns from file
    rows, data = read_file(input_colfmt, [])

    columns = list(data.keys())
    output_rows = list(zip(*data.values()))

    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(output_rows)

    print(f"Converted back to CSV → {output_csv}")
