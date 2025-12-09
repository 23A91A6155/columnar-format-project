import csv
import struct
import zlib
import json
import os


def write_custom_format(csv_path, output_path):
    # Load CSV into columns
    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    num_rows = len(rows)
    columns = reader.fieldnames
    num_cols = len(columns)

    # Separate data into column lists
    column_data = {col: [] for col in columns}
    for row in rows:
        for col in columns:
            column_data[col].append(row[col])

    # Schema metadata
    schema = []
    for col in columns:
        if col == "id":
            type_id = 1  # int32
        elif col == "price":
            type_id = 2  # float64
        else:
            type_id = 3  # string
        schema.append({"name": col, "type": type_id})

    schema_json = json.dumps(schema).encode("utf-8")
    schema_len = len(schema_json)

    # Column blocks and metadata
    column_blocks = []
    metadata_entries = []

    # Offset tracker (will update later when writing file)
    header_size_placeholder = 0

    for col in columns:
        type_id = 1 if col == "id" else 2 if col == "price" else 3

        # Pack values
        if type_id == 1:  # int32
            packed = b''.join(struct.pack('<i', int(v)) for v in column_data[col])
        elif type_id == 2:  # float64
            packed = b''.join(struct.pack('<d', float(v)) for v in column_data[col])
        else:  # string
            encoded_strings = [v.encode("utf-8") for v in column_data[col]]
            offsets = []
            current = 0
            for s in encoded_strings:
                offsets.append(current)
                current += len(s)
            offsets.append(current)

            packed_offsets = b''.join(struct.pack('<Q', o) for o in offsets)
            packed_strings = b''.join(encoded_strings)
            packed = packed_offsets + packed_strings

        # Compress column data
        compressed = zlib.compress(packed)

        # Store block for writing later
        column_blocks.append(compressed)

        # Metadata (uncompressed + compressed size, type, name later)
        metadata_entries.append({
            "name": col,
            "type": type_id,
            "uncompressed_size": len(packed),
            "compressed_size": len(compressed),
            "offset": 0,  # fill later
        })

    # Write file
    with open(output_path, "wb") as f:
        # Write header
        f.write(b"COLUMNR1")  # Magic 8 bytes
        f.write(struct.pack('<B', 1))  # Version 1
        f.write(struct.pack('<I', 0))  # Placeholder for header length
        f.write(struct.pack('<Q', num_rows))
        f.write(struct.pack('<H', num_cols))
        f.write(struct.pack('<H', 0))  # Flags

        # Write schema JSON
        f.write(struct.pack('<I', schema_len))
        f.write(schema_json)

        # Write metadata (names + sizes)
        for m in metadata_entries:
            name_bytes = m["name"].encode("utf-8")
            f.write(struct.pack('<H', len(name_bytes)))
            f.write(name_bytes)
            f.write(struct.pack('<B', m["type"]))
            f.write(struct.pack('<B', 0))  # null flag disabled
            f.write(struct.pack('<Q', m["uncompressed_size"]))
            f.write(struct.pack('<Q', m["compressed_size"]))
            m["offset_pos"] = f.tell()
            f.write(struct.pack('<Q', 0))  # placeholder for offset

        # Compute header length
        header_end = f.tell()
        header_len = header_end - 13  # everything after HeaderLen field

        # Go back and update header length
        f.seek(9)
        f.write(struct.pack('<I', header_len))

        # Write column data blocks & update offsets
        f.seek(header_end)
        for m, block in zip(metadata_entries, column_blocks):
            offset = f.tell()
            f.write(block)
            current = f.tell()

            f.seek(m["offset_pos"])
            f.write(struct.pack('<Q', offset))
            f.seek(current)

    print(f"File written OK → {output_path}")
