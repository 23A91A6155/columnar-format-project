# Columnar Binary File Format — Specification (Version 1)

This document defines the full binary layout of the custom columnar file format implemented in this project. The format supports column-wise compression, selective read performance, and efficient string storage.

---

## 1️⃣ Endianness
All numeric fields are stored in **Little Endian**.

---

## 2️⃣ File Layout Overview

+------------------+
| Magic (8 bytes) |
| Version (1 byte) |
| HeaderLen (4B) |
| NumRows (8B) |
| NumCols (2B) |
| Flags (2B) |
+------------------+
| Schema JSON |
+------------------+
| Column Metadata |
+------------------+
| Column Data |
+------------------+

---

## 3️⃣ Header Fields

| Field             | Type   | Size | Description |
|------------------|--------|------|-------------|
| Magic             | ASCII  | 8B   | Fixed value: `COLUMNR1` |
| Version           | uint8  | 1B   | Format version — currently `1` |
| Header Length     | uint32 | 4B   | Total bytes before column data starts |
| Number of Rows    | uint64 | 8B   | Total rows in file |
| Number of Columns | uint16 | 2B   | Columns stored |
| Flags             | uint16 | 2B   | Reserved for future compression features |

---

## 4️⃣ Schema Block

| Field | Type | Size |
|-------|------|------|
| Schema JSON Length | uint32 | 4B |
| Schema JSON | UTF-8 | Variable |

## Example Schema:
```json
[
  {"name": "id", "type": "int32"},
  {"name": "price", "type": "float64"},
  {"name": "name", "type": "string"}
]
## Column Metadata Table

Repeated for each column:
| Field             | Type   | Size                                   |
| ----------------- | ------ | -------------------------------------- |
| Name Length       | uint16 | 2B                                     |
| Name              | UTF-8  | variable                               |
| Type ID           | uint8  | 1B (1=int32, 2=float64, 3=utf8-string) |
| Has Nulls         | uint8  | 1B                                     |
| Uncompressed Size | uint64 | 8B                                     |
| Compressed Size   | uint64 | 8B                                     |
| Data Offset       | uint64 | 8B (absolute file offset)              |

## Column Data Layout

Column data is stored after metadata, in compressed form (zlib).

6.1 Numeric Columns (int32 / float64)
[ Null Bitmap ] [ Packed Values ]
## 6.2 String Columns
+-------------------------+
| Null Bitmap             |
| Offsets (uint64 * N+1)  |
| UTF-8 String Bytes      |
+-------------------------+
Offsets allow O(1) string slicing.

## Null Bitmap Format

1 bit per row → 1 = non-null, 0 = null

Bits stored LSB-first per byte

Size = (NumRows + 7) // 8 bytes
Example:
Values: [A, None, B, C]
Bitmap: 1 0 1 1 → 0b1101 = 0x0D
## Flags (Future Use)
| Bit    | Meaning             |
| ------ | ------------------- |
| 0      | Compression enabled |
| Others | Reserved            |
## Future Extensions

Checksums for corruption detection

Multi-column group compression

Random row access index (row groups)

Support for more data types

