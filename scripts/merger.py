#!/usr/bin/env python3
"""
CSV Flow Merger
Recursively finds and merges all CSV flow files from CICFlowMeter into a single timestamped file.
Features:
- Automatic timestamp-based output filenames
- Log rotation every 20 minutes
- Skips empty files and header-only files
- Merges all flow data with a single header
"""

import csv
import argparse
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from datetime import datetime


def setup_logging(log_dir="logs"):
    """
    Setup logging with rotation every 20 minutes.

    Args:
        log_dir: Directory to store log files (default: 'logs')

    Returns:
        Logger instance
    """
    # Create logs directory if it doesn't exist
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)

    # Create logger
    logger = logging.getLogger("csv_merger")
    logger.setLevel(logging.INFO)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create TimedRotatingFileHandler (rotates every 20 minutes)
    log_file = log_path / "merger.log"
    handler = TimedRotatingFileHandler(
        filename=log_file,
        when='M',           # M = minutes
        interval=20,        # Every 20 minutes
        backupCount=50,     # Keep last 50 log files
        encoding='utf-8'
    )

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)

    # Add handler to logger
    logger.addHandler(handler)

    # Also log to console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


def find_csv_files(directory):
    """
    Recursively find all CSV files in the given directory.

    Args:
        directory: Path to the directory to search

    Returns:
        List of Path objects for all CSV files found, sorted by name
    """
    directory_path = Path(directory)

    if not directory_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not directory_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    # Recursively find all .csv files
    csv_files = list(directory_path.rglob("*.csv"))

    return sorted(csv_files)


def merge_csv_files(csv_files, output_file, skip_headers=True, logger=None):
    """
    Merge multiple CSV flow files into a single file.

    Args:
        csv_files: List of CSV file paths to merge
        output_file: Path to the output merged CSV file
        skip_headers: If True, only include headers from the first file (default: True)
        logger: Logger instance for logging messages

    Returns:
        dict: Statistics about the merge operation
    """
    if logger is None:
        logger = logging.getLogger("csv_merger")

    stats = {
        'files_processed': 0,
        'files_skipped': 0,
        'total_rows': 0
    }

    if not csv_files:
        logger.info("No CSV files found to merge.")
        print("No CSV files found to merge.")
        return stats

    logger.info(f"Found {len(csv_files)} CSV file(s)")
    print(f"Found {len(csv_files)} CSV file(s):")
    for csv_file in csv_files:
        logger.debug(f"  - {csv_file}")
        print(f"  - {csv_file}")

    logger.info(f"Merging into: {output_file}")
    print(f"\nMerging into: {output_file}")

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
                        logger.warning(f"Skipped {csv_file} (empty file)")
                        print(f"  [SKIP] {csv_file} (empty file)")
                        stats['files_skipped'] += 1
                        continue

                    # Read all data rows into a list to check if there's any data
                    data_rows = list(reader)

                    # Skip files with no data rows (only header)
                    if not data_rows:
                        logger.warning(f"Skipped {csv_file} (no data rows)")
                        print(f"  [SKIP] {csv_file} (no data rows)")
                        stats['files_skipped'] += 1
                        continue

                    # Initialize writer with the first valid file's header
                    if writer is None:
                        writer = csv.writer(outfile)
                        writer.writerow(header)
                        header_written = True
                    # For subsequent files with skip_headers, don't write header again
                    elif not skip_headers:
                        writer.writerow(header)

                    # Write all data rows
                    for row in data_rows:
                        writer.writerow(row)

                    stats['files_processed'] += 1
                    stats['total_rows'] += len(data_rows)
                    logger.info(f"Processed {csv_file} ({len(data_rows)} rows)")
                    print(f"  [OK] {csv_file} ({len(data_rows)} rows)")

            except Exception as e:
                logger.error(f"Error processing {csv_file}: {e}")
                print(f"  [ERROR] {csv_file}: {e}")
                stats['files_skipped'] += 1

    logger.info(f"Successfully merged {stats['files_processed']} file(s) with {stats['total_rows']} total rows into: {output_file}")
    print(f"\n[SUCCESS] Merged {stats['files_processed']} file(s) with {stats['total_rows']} total rows into: {output_file}")

    if stats['files_skipped'] > 0:
        logger.warning(f"Skipped {stats['files_skipped']} file(s) with no data rows")
        print(f"  (Skipped {stats['files_skipped']} file(s) with no data rows)")

    return stats


def main():
    """
    Main function to parse arguments and run the CSV merger.
    """
    parser = argparse.ArgumentParser(
        description="Recursively find and merge all CSV flow files in a directory",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /flow                              # Output: 20251023_143052.csv
  %(prog)s /flow -o merged_flows.csv          # Output: merged_flows.csv
  %(prog)s /flow --keep-all-headers           # Keep headers from all files
  %(prog)s /flow --log-dir /app/logs          # Custom log directory
        """,
    )

    parser.add_argument(
        "directory",
        help="Directory to search for CSV flow files"
    )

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

    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Directory for log files (default: logs)",
    )

    args = parser.parse_args()

    # Setup logging with 20-minute rotation
    logger = setup_logging(args.log_dir)

    # Generate timestamp-based filename if no output specified
    if args.output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = f"{timestamp}.csv"

    try:
        logger.info(f"Starting CSV merge operation from directory: {args.directory}")
        logger.info(f"Output file: {args.output}")

        # Find all CSV files
        csv_files = find_csv_files(args.directory)

        if not csv_files:
            logger.warning(f"No CSV files found in {args.directory}")
            print(f"No CSV files found in {args.directory}")
            return 0

        # Merge the files
        stats = merge_csv_files(
            csv_files,
            args.output,
            skip_headers=not args.keep_all_headers,
            logger=logger
        )

        logger.info(f"CSV merge operation completed successfully - Processed: {stats['files_processed']}, Skipped: {stats['files_skipped']}, Total rows: {stats['total_rows']}")
        return 0

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"Error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())