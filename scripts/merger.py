#!/usr/bin/env python3
"""
Recursively find all CSV files in a directory and merge them into a single file.
"""

import os
import csv
import argparse
from pathlib import Path
from datetime import datetime
from datetime import datetime


def find_csv_files(directory):
    """
    Recursively find all CSV files in the given directory.

    Args:
        directory: Path to the directory to search

    Returns:
        List of Path objects for all CSV files found
    """
    csv_files = []
    directory_path = Path(directory)

    if not directory_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not directory_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    # Recursively find all .csv files
    csv_files = list(directory_path.rglob("*.csv"))

    return sorted(csv_files)


def merge_csv_files(csv_files, output_file, skip_headers=True):
    """
    Merge multiple CSV files into a single file.

    Args:
        csv_files: List of CSV file paths to merge
        output_file: Path to the output merged CSV file
        skip_headers: If True, only include headers from the first file
    """
    if not csv_files:
        print("No CSV files found to merge.")
        return

    print(f"Found {len(csv_files)} CSV file(s):")
    for csv_file in csv_files:
        print(f"  - {csv_file}")

    print(f"\nMerging into: {output_file}")

    files_processed = 0
    files_skipped = 0

    with open(output_file, "w", newline="", encoding="utf-8") as outfile:
        writer = None
        header_written = False

        for csv_file in csv_files:
            try:
                with open(csv_file, "r", newline="", encoding="utf-8") as infile:
                    reader = csv.reader(infile)

                    # Read the first row (header)
                    try:
                        header = next(reader)
                    except StopIteration:
                        print(f"  ⊘ Skipped {csv_file} (empty file)")
                        files_skipped += 1
                        continue

                    # Read all data rows into a list to check if there's any data
                    data_rows = list(reader)

                    # Skip files with no data rows (only header)
                    if not data_rows:
                        print(f"  ⊘ Skipped {csv_file} (no data rows)")
                        files_skipped += 1
                        continue

                    # Initialize writer with the first valid file's header
                    if writer is None:
                        writer = csv.writer(outfile)
                        writer.writerow(header)
                        header_written = True

                    # For subsequent files with skip_headers, don't write header again
                    if files_processed > 0 and not skip_headers:
                        writer.writerow(header)

                    # Write all data rows
                    for row in data_rows:
                        writer.writerow(row)

                    print(f"  ✓ Processed {csv_file} ({len(data_rows)} rows)")
                    files_processed += 1

            except Exception as e:
                print(f"  ✗ Error processing {csv_file}: {e}")
                files_skipped += 1

    print(f"\n✓ Successfully merged {files_processed} file(s) into: {output_file}")
    if files_skipped > 0:
        print(f"  (Skipped {files_skipped} file(s) with no data rows)")


def main():
    parser = argparse.ArgumentParser(
        description="Recursively find and merge all CSV files in a directory",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /path/to/directory                    # Output: 20250423_143052.csv
  %(prog)s /path/to/directory -o merged.csv      # Output: merged.csv
  %(prog)s /path/to/directory --keep-all-headers
        """,
    )

    parser.add_argument("directory", help="Directory to search for CSV files")

    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output file name (default: YYYYMMDD_HHMMSS.csv with current timestamp)",
    )

    parser.add_argument(
        "--keep-all-headers",
        action="store_true",
        help="Keep headers from all files (default: only keep first file's header)",
    )

    args = parser.parse_args()

    # Generate timestamp-based filename if no output specified
    if args.output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = f"{timestamp}.csv"

    try:
        # Find all CSV files
        csv_files = find_csv_files(args.directory)

        if not csv_files:
            print(f"No CSV files found in {args.directory}")
            return

        # Merge the files
        merge_csv_files(csv_files, args.output, skip_headers=not args.keep_all_headers)

    except Exception as e:
        print(f"Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
