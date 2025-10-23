#!/bin/bash
# One-time script to export all current logs to .logs directory

LOG_DIR=".logs"
mkdir -p "$LOG_DIR"

echo "Exporting logs to $LOG_DIR..."

# Export logs from each container
echo "Exporting nginx logs..."
docker logs flowmeter-nginx-1 > "$LOG_DIR/nginx.log" 2>&1

echo "Exporting tcpdump logs..."
docker logs pcap-capture > "$LOG_DIR/tcpdump.log" 2>&1

echo "Exporting cicflowmeter logs..."
docker logs flowmeter-cicflowmeter-1 > "$LOG_DIR/cicflowmeter.log" 2>&1

echo "Exporting logmerger logs..."
docker logs flowmeter-logmerger-1 > "$LOG_DIR/logmerger.log" 2>&1

echo "Log export complete!"
echo ""
echo "Logs saved to:"
ls -lh "$LOG_DIR"/*.log 2>/dev/null || echo "No logs found"
