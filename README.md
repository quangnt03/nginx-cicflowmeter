# Flowmeter

A containerized network traffic monitoring and flow analysis system that captures HTTP/HTTPS packets, processes them into network flow statistics, and exports comprehensive CSV reports for network analysis and security monitoring.

[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.9-3776AB?logo=python)](https://www.python.org/)
[![Nginx](https://img.shields.io/badge/Nginx-Latest-009639?logo=nginx)](https://nginx.org/)

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
  - [Starting the System](#starting-the-system)
  - [Stopping the System](#stopping-the-system)
  - [Viewing Logs](#viewing-logs)
  - [Accessing Output Files](#accessing-output-files)
- [Configuration](#configuration)
- [Data Flow Pipeline](#data-flow-pipeline)
- [Output Format](#output-format)
- [Directory Structure](#directory-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Overview

**Flowmeter** is a comprehensive network traffic analysis system built with Docker that provides automated capture, processing, and analysis of network flows. The system leverages the CICFlowMeter tool (from the Canadian Institute for Cybersecurity) to generate detailed flow statistics suitable for:

- Network behavior profiling
- Intrusion detection system (IDS) training data
- Network security monitoring
- Traffic pattern analysis
- Research and development in network security

The entire pipeline runs continuously in Docker containers, automatically processing network traffic and generating timestamped CSV reports.

## Features

- **Automated Packet Capture**: Continuous capture of HTTP/HTTPS traffic using tcpdump
- **Flow Statistics Generation**: Converts raw packets into bidirectional flow statistics with 80+ features
- **CSV Export**: Automated merging and export of flow data in CSV format with timestamp-based filenames
- **Containerized Architecture**: Easy deployment and scaling with Docker Compose
- **Time-Based Rotation**: Automatic rotation of PCAP files every 30 seconds
- **Real-Time Processing**: Continuous monitoring and processing pipeline (checks every 30 seconds)
- **Log Management**: Comprehensive logging with 20-minute rotation for merger logs
- **Container Log Export**: Automated log collection to `.logs/` directory with rotation
- **Smart File Handling**: Automatically skips empty PCAP files and header-only CSV files
- **Minimal Configuration**: Works out of the box with sensible defaults

## Architecture

The system consists of four interconnected Docker services:

```
┌─────────────────────────────────────────────────────────────┐
│                    Flowmeter Architecture                    │
└─────────────────────────────────────────────────────────────┘

  ┌─────────┐
  │  Nginx  │  Web server generating HTTP/HTTPS traffic
  │ :8080   │  IP: 172.20.0.2
  └────┬────┘
       │
       ▼
  ┌─────────┐
  │ tcpdump │  Captures packets from nginx network interface
  │         │  Rotates PCAP files every 30 seconds
  └────┬────┘
       │
       ▼
    ./.pcap/
       │
       ▼
  ┌──────────────┐
  │ CICFlowMeter │  Processes PCAP files into flow CSV files
  │              │  Generates network flow statistics
  │              │  Cleans up empty PCAP files automatically
  └──────┬───────┘
         │
         ▼
      ./.flow/
         │
         ▼
  ┌──────────────┐
  │  LogMerger   │  Merges all CSV files into single output
  │              │  Creates timestamped consolidated reports
  │              │  Runs every 30 seconds, cleans up source files
  │              │  Logs to .output/logs/ with 20-min rotation
  └──────┬───────┘
         │
         ▼
     ./.output/
```

### Service Components

1. **Nginx** - Web server and traffic generation point
   - Listens on ports 80 (HTTP) and 443 (HTTPS)
   - Mapped to host port 8080
   - Serves status page and test endpoints

2. **tcpdump** - Packet capture service
   - Captures TCP traffic on ports 80 and 443
   - Rotates files every 30 seconds
   - Outputs to `./.pcap/` with format: `MMDDYYYY_HHMMSS.pcap`

3. **CICFlowMeter** - Flow analysis engine
   - Processes PCAP files into bidirectional flows
   - Generates CSV files with 80+ flow features
   - Automatically cleans up empty PCAP files
   - Outputs to `./.flow/` directory

4. **LogMerger** - CSV consolidation service
   - Runs continuously, checks every 30 seconds
   - Recursively finds all CSV files in `./.flow/`
   - Merges into single timestamped output file (format: `YYYYMMDD_HHMMSS.csv`)
   - Skips empty files and header-only files
   - Cleans up source CSV files after successful merge
   - Logs operations with 20-minute rotation

## Prerequisites

Before running Flowmeter, ensure you have the following installed:

- **Docker Engine** (version 20.10 or higher)
  - [Install Docker](https://docs.docker.com/get-docker/)

- **Docker Compose** (version 2.0 or higher)
  - [Install Docker Compose](https://docs.docker.com/compose/install/)

- **Operating System**:
  - Linux (recommended)
  - macOS
  - Windows with WSL2

- **Hardware Requirements**:
  - Minimum 2GB RAM
  - 5GB free disk space (for PCAP and flow storage)
  - Network interface for traffic capture

### Verify Installation

```bash
# Check Docker version
docker --version

# Check Docker Compose version
docker-compose --version
```

## Installation

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd flowmeter
   ```

2. **Create required directories**:

   ```bash
   mkdir -p .pcap .flow .output .logs
   ```

   These directories will store:
   - `.pcap/` - Raw packet capture files
   - `.flow/` - Processed flow CSV files
   - `.output/` - Merged CSV reports
   - `.logs/` - Container logs

3. **Verify directory structure**:

   ```bash
   ls -la
   # Should show: docker-compose.yaml, Dockerfile.*, nginx/, scripts/, .pcap/, .flow/, .output/, .logs/
   ```

## Usage

### Starting the System

Start all services in detached mode:

```bash
docker-compose up -d
```

This command will:
1. Pull required Docker images (nginx, tcpdump, etc.)
2. Build custom images (cicflowmeter, logmerger)
3. Create network bridge (172.20.0.0/24)
4. Start all four services in the correct order

**Expected output**:
```
[+] Running 4/4
 ✔ Container flowmeter-nginx-1          Started
 ✔ Container pcap-capture               Started
 ✔ Container flowmeter-cicflowmeter-1   Started
 ✔ Container flowmeter-logmerger-1      Started
```

### Verifying the System

1. **Check service status**:

   ```bash
   docker-compose ps
   ```

   All services should show `Up` status.

2. **Access the web interface**:

   Open your browser and navigate to:
   ```
   http://localhost:8080
   ```

   You should see the Nginx status page.

3. **Generate test traffic**:

   ```bash
   # Send some HTTP requests to generate traffic
   curl http://localhost:8080
   curl http://localhost:8080
   curl http://localhost:8080
   ```

4. **Wait for processing** (30-60 seconds):

   The system needs time to capture, process, and merge flows.

### Stopping the System

Stop all services:

```bash
docker-compose down
```

Stop and remove volumes (deletes captured data):

```bash
docker-compose down -v
```

### Viewing Logs

View logs for all services:

```bash
docker-compose logs -f
```

View logs for a specific service:

```bash
docker-compose logs -f nginx
docker-compose logs -f tcpdump
docker-compose logs -f cicflowmeter
docker-compose logs -f logmerger
```

### Exporting Container Logs

Export all container logs to `.logs/` directory:

```bash
# One-time export
./scripts/export_logs.sh

# Continuous log collection (every 60 seconds)
./scripts/collect_logs.sh

# Run in background
nohup ./scripts/collect_logs.sh > /dev/null 2>&1 &
```

Logs are stored in:
- `.logs/nginx.log` - Nginx web server logs
- `.logs/tcpdump.log` - Packet capture logs
- `.logs/cicflowmeter.log` - Flow processing logs
- `.logs/logmerger.log` - CSV merger logs

### Accessing Output Files

**PCAP Files** (raw packet captures):
```bash
ls -lh .pcap/
# Example: 01232025_143052.pcap
```

**Flow CSV Files** (processed flows):
```bash
ls -lh .flow/
# Example: 01232025_143052_Flow.csv
```

**Merged Output** (consolidated reports):
```bash
ls -lh .output/
# Example: 20251023_143052.csv
```

**View merged output**:
```bash
# View first 10 lines with headers
head .output/*.csv

# Count total flows
wc -l .output/*.csv

# View latest merged file
ls -t .output/*.csv | head -1 | xargs head
```

## Configuration

### Adjusting PCAP Rotation Interval

Edit `docker-compose.yaml` and modify the tcpdump service command:

```yaml
services:
  tcpdump:
    command: [ "-i", "eth0", "-n", "-tt", "-G", "60", "-w", "/tcpdump/%m%d%Y_%H%M%S.pcap", "tcp port 80 or tcp port 443" ]
    #                                                ^^
    #                                            Change 30 to desired seconds
```

### Changing Capture Ports

Modify the tcpdump filter in `docker-compose.yaml`:

```yaml
command: [ "-i", "eth0", "-n", "-tt", "-G", "30", "-w", "/tcpdump/%m%d%Y_%H%M%S.pcap", "tcp port 80 or tcp port 443 or tcp port 8443" ]
#                                                                                                          ^^^^^^^^^^^^^^^^^^^
#                                                                                        Add additional ports as needed
```

### Customizing Nginx Configuration

Edit files in the `nginx/` directory:

- `nginx/nginx.conf` - Main configuration
- `nginx/conf.d/default.conf` - Server block configuration
- `nginx/html/index.html` - Landing page

After changes, restart the services:

```bash
docker-compose restart nginx
```

### Adjusting Network Subnet

Edit the network configuration in `docker-compose.yaml`:

```yaml
networks:
  monitoring:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/24
          gateway: 172.20.0.1
```

## Data Flow Pipeline

The complete data processing pipeline:

```
1. Traffic Generation
   └─> Nginx serves HTTP/HTTPS requests on ports 80/443

2. Packet Capture
   └─> tcpdump captures packets from nginx network interface
       └─> Saves PCAP files every 30 seconds: ./.pcap/MMDDYYYY_HHMMSS.pcap

3. Flow Analysis
   └─> CICFlowMeter monitors ./.pcap/ directory
       └─> Cleans up empty PCAP files
       └─> Processes each PCAP file into bidirectional flows
           └─> Generates CSV files: ./.flow/MMDDYYYY_HHMMSS_Flow.csv

4. CSV Consolidation (every 30 seconds)
   └─> LogMerger recursively scans ./.flow/ directory
       └─> Merges all CSV files (skipping empty and header-only files)
           └─> Outputs merged file: ./.output/YYYYMMDD_HHMMSS.csv
           └─> Cleans up source CSV files
           └─> Logs to .output/logs/merger.log (rotates every 20 minutes)
```

**Processing Time**: Typically 30-90 seconds from packet capture to merged CSV output.

## Output Format

The merged CSV output contains bidirectional network flows with 80+ features, including:

### Core Flow Features
- Source/Destination IP addresses and ports
- Protocol information
- Flow duration and timestamps
- Total forward/backward packets and bytes

### Statistical Features
- Packet length statistics (mean, max, min, std)
- Inter-arrival time statistics
- Flow byte rate and packet rate
- Active/idle time statistics

### Flag-Based Features
- TCP flag counts (FIN, SYN, RST, PSH, ACK, URG, CWE, ECE)
- Flag ratios and distributions

### Example CSV Columns
```
Flow ID, Source IP, Source Port, Destination IP, Destination Port, Protocol,
Timestamp, Flow Duration, Total Fwd Packets, Total Bwd Packets,
Total Length Fwd Packets, Total Length Bwd Packets, Fwd Packet Length Max,
Fwd Packet Length Min, Fwd Packet Length Mean, Fwd Packet Length Std, ...
```

## Directory Structure

```
flowmeter/
├── docker-compose.yaml           # Main orchestration file with logging config
├── Dockerfile.cicflowmeter       # CICFlowMeter builder image
├── Dockerfile.output             # LogMerger service image
├── README.md                     # This file
├── .gitignore                    # Git ignore patterns
│
├── nginx/                        # Nginx configuration and assets
│   ├── nginx.conf               # Main nginx configuration
│   ├── conf.d/                  # Server configurations
│   ├── sites-available/         # Available site configurations
│   ├── sites-enabled/           # Enabled site configurations
│   ├── static/                  # Static assets
│   ├── includes/                # Reusable config snippets
│   ├── custom.conf.d/           # Custom configurations
│   └── log/                     # Nginx access/error logs
│
├── scripts/                      # Utility scripts
│   ├── merger.py                # CSV merging script (main)
│   ├── test_merger.py           # Merger test script
│   ├── go.sh                    # CICFlowMeter entrypoint script
│   ├── collect_logs.sh          # Continuous log collection service
│   ├── export_logs.sh           # One-time log export script
│   └── README_MERGER.md         # Merger documentation
│
├── .pcap/                       # PCAP output directory (gitignored)
│   └── *.pcap                   # Raw packet captures (30-second intervals)
│
├── .flow/                       # Flow CSV directory (gitignored)
│   └── *_Flow.csv               # Processed flow statistics
│
├── .output/                     # Merged output directory (gitignored)
│   ├── *.csv                    # Final merged CSV reports (YYYYMMDD_HHMMSS.csv)
│   └── logs/                    # Merger application logs
│       └── merger.log           # Rotates every 20 minutes
│
└── .logs/                       # Container logs directory (gitignored)
    ├── README.md                # Log management documentation
    ├── nginx.log                # Nginx container logs
    ├── tcpdump.log              # tcpdump container logs
    ├── cicflowmeter.log         # CICFlowMeter container logs
    └── logmerger.log            # LogMerger container logs
```

## Troubleshooting

### Services Not Starting

**Problem**: `docker-compose up -d` fails

**Solution**:
```bash
# Check Docker daemon is running
sudo systemctl status docker

# Check for port conflicts
sudo netstat -tulpn | grep 8080

# View detailed error logs
docker-compose up
```

### No PCAP Files Generated

**Problem**: `.pcap/` directory is empty

**Solution**:
```bash
# Check tcpdump service logs
docker-compose logs tcpdump

# Verify network interface
docker exec pcap-capture ip addr

# Ensure permissions
chmod 777 .pcap/

# Check if directory exists
mkdir -p .pcap
```

### No Flow CSV Files Generated

**Problem**: `.flow/` directory is empty

**Solution**:
```bash
# Check CICFlowMeter logs
docker-compose logs cicflowmeter

# Verify PCAP files exist and contain data
ls -lh .pcap/
tcpdump -r .pcap/<filename>.pcap -c 10

# Check for empty PCAP files (automatically cleaned)
find .pcap/ -name "*.pcap" -size 0

# Restart the CICFlowMeter service
docker-compose restart cicflowmeter
```

### No Merged Output

**Problem**: `.output/` directory is empty

**Solution**:
```bash
# Check LogMerger logs (should show continuous operation)
docker-compose logs logmerger

# Verify LogMerger is running
docker-compose ps logmerger

# Check if flow CSV files exist
ls -lh .flow/*.csv

# Manually test the merger script
docker exec flowmeter-logmerger-1 python /app/logmerger.py /flow -o /app/output/test.csv

# Verify flow CSV files contain data (not just headers)
head .flow/*.csv
wc -l .flow/*.csv
```

### Permission Denied Errors

**Problem**: Permission issues with volumes

**Solution**:
```bash
# Fix directory permissions
chmod -R 777 .pcap/ .flow/ .output/ .logs/

# On Linux, check SELinux contexts
sudo chcon -Rt svirt_sandbox_file_t .pcap/ .flow/ .output/ .logs/
```

### High Disk Usage

**Problem**: PCAP and flow files consuming too much space

**Solution**:
```bash
# Clean old PCAP files (older than 1 day)
find .pcap/ -name "*.pcap" -mtime +1 -delete

# Clean old flow CSV files (older than 1 day)
find .flow/ -name "*.csv" -mtime +1 -delete

# Compress old output files
gzip .output/*.csv

# Clean old container logs
find .logs/ -name "*.log.*" -mtime +7 -delete
```

### Container Crashes or Restarts

**Problem**: Services keep restarting

**Solution**:
```bash
# Check resource usage
docker stats

# Inspect specific container
docker inspect flowmeter-cicflowmeter-1

# Increase Docker memory allocation (Docker Desktop)
# Settings > Resources > Memory: Increase to 4GB

# Check system resources
free -h
df -h
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add some feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Clone your fork
git clone <your-fork-url>
cd flowmeter

# Create development branch
git checkout -b develop

# Make changes and test
docker-compose up --build

# Run tests
docker-compose exec logmerger python -m pytest
```

## License

This project is open source and available under the MIT License.

---

## Additional Resources

- [CICFlowMeter GitHub](https://github.com/ahlashkari/CICFlowMeter)
- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [tcpdump Manual](https://www.tcpdump.org/manpages/tcpdump.1.html)
- [Merger Script Documentation](scripts/README_MERGER.md)
- [Container Logs Documentation](.logs/README.md)

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review troubleshooting section above

---

**Built with**: Docker • Nginx • tcpdump • CICFlowMeter • Python
