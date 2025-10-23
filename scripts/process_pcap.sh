#!/bin/bash

# PCAP to CSV Flow Processor using CICFlowMeter
# Monitors /pcap directory for new .pcap files and processes them

PCAP_DIR="/pcap"
OUTPUT_DIR="/output"
PROCESSED_DIR="/pcap/processed"

# Create directories
mkdir -p "$OUTPUT_DIR"
mkdir -p "$PROCESSED_DIR"

echo "CICFlowMeter PCAP Processor started..."
echo "Monitoring: $PCAP_DIR"
echo "Output directory: $OUTPUT_DIR"
echo "Processed files moved to: $PROCESSED_DIR"
echo ""

# Track processed files
declare -A processed_files

# Function to process a PCAP file
process_pcap() {
    local pcap_file="$1"
    local filename=$(basename "$pcap_file" .pcap)
    local output_file="$OUTPUT_DIR/${filename}.csv"

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Processing: $pcap_file"

    # Run CICFlowMeter on the PCAP file
    if cicflowmeter -f "$pcap_file" -c "$output_file" 2>&1 | tee -a /var/log/cicflowmeter.log; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Successfully processed: $filename"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Output saved to: $output_file"

        # Move processed file to processed directory
        mv "$pcap_file" "$PROCESSED_DIR/"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Moved to: $PROCESSED_DIR/$filename.pcap"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Error processing: $pcap_file"
    fi
    echo ""
}

# Main loop - monitor for new PCAP files
while true; do
    # Find all .pcap files in the directory
    for pcap_file in "$PCAP_DIR"/*.pcap; do
        # Skip if no files found (glob doesn't match)
        [ -e "$pcap_file" ] || continue

        # Get file size
        filesize=$(stat -f%z "$pcap_file" 2>/dev/null || stat -c%s "$pcap_file" 2>/dev/null || echo "0")

        # Only process files that are:
        # 1. Not currently being written to (size hasn't changed in 5 seconds)
        # 2. Not already processed
        # 3. Have some content (size > 0)

        if [ "$filesize" -gt 0 ] && [ ! -f "$PROCESSED_DIR/$(basename "$pcap_file")" ]; then
            # Wait a bit to ensure file is completely written
            sleep 5

            # Check if file size is stable (file writing completed)
            new_filesize=$(stat -f%z "$pcap_file" 2>/dev/null || stat -c%s "$pcap_file" 2>/dev/null || echo "0")

            if [ "$filesize" -eq "$new_filesize" ]; then
                # File is stable, process it
                process_pcap "$pcap_file"
            fi
        fi
    done

    # Wait before checking again
    sleep 10
done
