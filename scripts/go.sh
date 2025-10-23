#!/bin/bash
if [ "$1" = "sh" ]; then
    exec sh -l
elif [ "$1" = "bash" ]; then
    exec bash --login
elif [ "$#" -ne 2 ]; then
    echo "Usage: docker run -v /path/to/pcap:/tmp/pcap cicflowmeter <input_path> <output_path>"
    echo ""
    echo "Input can be either:"
    echo "  - A single PCAP file: /tmp/pcap/input.pcap"
    echo "  - A folder containing PCAP files: /tmp/pcap/"
    echo ""
    echo "Examples:"
    echo "  Single file: docker run -v /path/to/pcap:/tmp/pcap cicflowmeter /tmp/pcap/input.pcap /tmp/pcap/output"
    echo "  Folder:      docker run -v /path/to/pcap:/tmp/pcap cicflowmeter /tmp/pcap /tmp/pcap/output"
    echo ""
    echo "Interactive shell:"
    echo "  docker run -it cicflowmeter bash"
    exit 1
fi

INPUT_PATH=$1
OUTPUT_PATH=$2

echo "Processing: $INPUT_PATH"
echo "Output to: $OUTPUT_PATH"

# Clean up empty PCAP files before processing
if [ -d "$INPUT_PATH" ]; then
    find "$INPUT_PATH" -name "*.pcap" -size 0 -delete 2>/dev/null
    echo "Cleaned up empty PCAP files"
fi

# Run CICFlowMeter Cmd class directly for command-line processing
cd /usr/CICFlowMeter-dist && \
CLASSPATH=$(echo lib/*.jar | tr " " ":") && \
java -cp "$CLASSPATH" -Djava.library.path="/usr/CICFlowMeter/jnetpcap/linux/jnetpcap-1.4.r1425" cic.cs.unb.ca.ifm.Cmd "$INPUT_PATH" "$OUTPUT_PATH" 2>&1