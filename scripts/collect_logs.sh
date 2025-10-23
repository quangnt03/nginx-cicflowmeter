#!/bin/bash
# Script to collect Docker container logs to .logs folder
# Runs continuously and saves logs with rotation

LOG_DIR=".logs"
INTERVAL=60  # Collect logs every 60 seconds
MAX_LOG_SIZE=10485760  # 10MB in bytes

# Create log directory if it doesn't exist
mkdir -p "$LOG_DIR"

echo "Starting log collection service..."
echo "Logs will be saved to: $LOG_DIR"
echo "Collection interval: ${INTERVAL}s"

# Function to rotate log if it's too large
rotate_log() {
    local log_file=$1
    if [ -f "$log_file" ]; then
        local size=$(stat -f%z "$log_file" 2>/dev/null || stat -c%s "$log_file" 2>/dev/null)
        if [ "$size" -gt "$MAX_LOG_SIZE" ]; then
            local timestamp=$(date +%Y%m%d_%H%M%S)
            mv "$log_file" "${log_file}.${timestamp}"
            echo "Rotated $log_file"
        fi
    fi
}

# Function to collect logs from a container
collect_container_logs() {
    local container=$1
    local service=$2
    local log_file="$LOG_DIR/${service}.log"

    # Check if container exists
    if docker ps -a --format '{{.Names}}' | grep -q "^${container}$"; then
        # Rotate if needed
        rotate_log "$log_file"

        # Get logs since last collection (last 2 minutes to have overlap)
        docker logs --since 2m "$container" >> "$log_file" 2>&1
    fi
}

# Main loop
while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Collecting logs..."

    # Collect logs from each service
    collect_container_logs "flowmeter-nginx-1" "nginx"
    collect_container_logs "pcap-capture" "tcpdump"
    collect_container_logs "flowmeter-cicflowmeter-1" "cicflowmeter"
    collect_container_logs "flowmeter-logmerger-1" "logmerger"

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Log collection complete. Next collection in ${INTERVAL}s"
    sleep "$INTERVAL"
done
