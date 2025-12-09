import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import time
from reader.reader import read_file
import csv

start = time.time()
read_file("output.colfmt", ["name"])
end = time.time()
print("Custom format read time:", round(end - start, 6), "seconds")

start = time.time()
with open("tests/sample.csv") as f:
    rows = list(csv.reader(f))
    col_index = rows[0].index("name")
    values = [r[col_index] for r in rows[1:]]
end = time.time()
print("CSV read time:", round(end - start, 6), "seconds")
