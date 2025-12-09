📌 Columnar File Format – Project Report / README
Course Project: Custom Binary Columnar Storage Format

📝 Project Overview

This project implements a custom binary columnar file format designed for efficient data storage and fast selective column reads. The system supports serialization from CSV → columnar format and deserialization back → CSV, including compression, metadata organization, and random access capabilities.

The project consists of:

Binary Format Specification (SPEC.md)

Writer Implementation – converts CSV to custom columnar file

Reader Implementation – reads full table or selected columns efficiently

CLI Conversion Tools

csv_to_custom

custom_to_csv

Validation & Performance Testing

📂 Format Specification Summary

A custom binary format with:

Component	Description
Magic Number	Identifies valid file type
Schema	Column names + data types
Metadata	Row count, column count
Column Offsets	Byte positions of each column block
Column Blocks	Individually compressed (zlib) binary data
Supported Data Types

INT32 (4-byte integers)

FLOAT64 (8-byte floating point)

UTF-8 Variable-Length Strings

String Encoding Strategy

All strings stored contiguously + separate offset block for fast lookup.

🏗 Writer Module

✔ Takes CSV as input
✔ Converts each column into separate contiguous binary block
✔ Compresses each block using zlib
✔ Writes header with metadata + offsets for fast seeking

Workflow:

CSV Input → Parse Columns → Encode by Type → Compress → Write Binary Format

📖 Reader Module

✔ Parses complete binary columnar file
✔ Reads entire table or selected columns only → fast column pruning
✔ Uses header metadata to seek directly to needed column positions
✔ Decompresses only requested data

Selective read advantage:
Only decompress required columns → improved performance over CSV scanning

🔧 CLI Conversion Tools
Tool	Function
csv_to_custom	Converts .csv → custom compressed binary format
custom_to_csv	Converts custom file → original CSV layout

Round-trip verification:

CSV → Columnar → CSV  == identical output

🧪 Testing & Validation

Conducted tests using simple and large CSV files

Validated memory layout using hex inspection

Automated script ensures:

Correct type packing

Compression & decompression accuracy

Identical round-trip output

💡 Performance:
Selective read of one column is significantly faster than scanning a multi-column CSV.

📊 Expected Outcomes Achieved
Requirement	Status
Detailed binary file specification	✔
Writer module with zlib compression	✔
Reader with selective column reads	✔
CSV → Custom → CSV conversion	✔
Demonstrated performance improvement	✔
📎 File Structure


🚀 Conclusion

This project successfully demonstrates the design and implementation of a high-performance, compressed, binary columnar storage format with selective read capability. All core and expected outcomes were achieved, proving efficiency gains over traditional CSV file access.