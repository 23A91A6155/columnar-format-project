import struct
import json
import zlib
import sys

MAGIC = b"COLUMNR1"

def read_column(f, meta, num_rows):
    f.seek(meta["offset"])
    compressed_data = f.read(meta["compressed_size"])
    data = zlib.decompress(compressed_data)

    if meta["type"] == 1:  # int32
        return list(struct.unpack(f"<{num_rows}i", data))

    elif meta["type"] == 2:  # float64
        return list(struct.unpack(f"<{num_rows}d", data))

    elif meta["type"] == 3:  # string
        # First read offsets (num_rows + 1 uint64 values)
        offsets = struct.unpack(f"<{num_rows+1}Q", data[:8*(num_rows+1)])
        string_bytes = data[8*(num_rows+1):]

        values = []
        for i in range(num_rows):
            start = offsets[i]
            end = offsets[i+1]
            values.append(string_bytes[start:end].decode("utf-8"))
        return values

    else:
        raise ValueError("Unknown column type")


def read_file(filename, selected_columns=None):
    with open(filename, "rb") as f:
        magic = f.read(8)
        if magic != MAGIC:
            raise ValueError("Not a valid custom file format")

        version = f.read(1)
        header_len = struct.unpack("<I", f.read(4))[0]
        num_rows = struct.unpack("<Q", f.read(8))[0]
        num_cols = struct.unpack("<H", f.read(2))[0]
        f.read(2)  # flags (unused)

        # Schema JSON
        schema_len = struct.unpack("<I", f.read(4))[0]
        schema = json.loads(f.read(schema_len).decode("utf-8"))

        # Read column metadata
        columns_meta = []
        for _ in range(num_cols):
            name_len = struct.unpack("<H", f.read(2))[0]
            name = f.read(name_len).decode("utf-8")
            col_type = struct.unpack("<B", f.read(1))[0]
            has_nulls = struct.unpack("<B", f.read(1))[0]
            uncompressed_size = struct.unpack("<Q", f.read(8))[0]
            compressed_size = struct.unpack("<Q", f.read(8))[0]
            offset = struct.unpack("<Q", f.read(8))[0]
            
            columns_meta.append({
                "name": name,
                "type": col_type,
                "has_nulls": has_nulls,
                "uncompressed_size": uncompressed_size,
                "compressed_size": compressed_size,
                "offset": offset,
            })

        # Read required columns
        data = {}
        for meta in columns_meta:
            if (selected_columns is None) or (meta["name"] in selected_columns):
                data[meta["name"]] = read_column(f, meta, num_rows)

        return num_rows, data


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python reader.py <col1,col2,...>")
        sys.exit(1)

    cols = sys.argv[1].split(",")
    rows, result = read_file("output.colfmt", cols)

    for i in range(rows):
        row_values = [str(result[c][i]) for c in cols]
        print(", ".join(row_values)) 