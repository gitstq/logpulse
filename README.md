<p align="center">
  <a href="README.md">English</a> | 
  <a href="README_CN.md">简体中文</a> | 
  <a href="README_TW.md">繁體中文</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/status-stable-brightgreen.svg" alt="Status">
</p>

# 📊 LogPulse - Lightweight Terminal Log Intelligent Analysis Engine

**LogPulse** is a powerful, zero-dependency CLI tool for intelligent log analysis, pattern detection, and anomaly alerting. Built for developers and system administrators who need quick insights from their log files.

## 🎉 Project Introduction

LogPulse solves the common pain points of log analysis:
- **Overwhelming log volume** - Quickly identify what matters
- **Pattern detection** - Automatically find errors, warnings, and anomalies
- **Multi-format support** - Works with Apache, Nginx, Syslog, JSON, and custom formats
- **Zero dependencies** - Pure Python 3.8+ with no external packages required

### 🌟 Self-developed Highlights
- **Intelligent Pattern Detection**: 10+ built-in patterns for common issues (timeouts, memory, auth failures)
- **Anomaly Detection**: Automatic detection of error spikes, burst patterns, and repeated errors
- **Multi-format Reports**: Generate text, JSON, or beautiful HTML reports
- **Real-time Tail**: Follow log files with syntax highlighting for errors and warnings

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔍 **Multi-format Parsing** | Apache, Nginx, Syslog, JSON, Application logs |
| 🎯 **Pattern Detection** | Errors, warnings, timeouts, memory issues, auth failures |
| ⚠️ **Anomaly Detection** | Error spikes, burst patterns, repeated errors |
| 📊 **Rich Reports** | Text, JSON, HTML output formats |
| 🔄 **Real-time Tail** | Follow mode with syntax highlighting |
| 📈 **Statistics** | Log level distribution, time analysis, top sources |
| 🛠️ **Zero Dependencies** | Pure Python 3.8+, no pip install needed |

## 🚀 Quick Start

### Requirements
- Python 3.8 or higher
- No external dependencies required!

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/logpulse.git
cd logpulse

# Or download directly
curl -O https://raw.githubusercontent.com/gitstq/logpulse/main/logpulse.py

# Make executable (optional)
chmod +x logpulse.py
```

### Basic Usage

```bash
# Analyze a log file
python logpulse.py analyze /var/log/app.log

# Generate HTML report
python logpulse.py analyze /var/log/nginx.log --format nginx --output report.html --format-output html

# Filter by log level
python logpulse.py analyze /var/log/syslog --level ERROR

# Tail a log file with highlighting
python logpulse.py tail /var/log/app.log --follow --highlight

# Show statistics
python logpulse.py stats /var/log/app.log
```

## 📖 Detailed Usage Guide

### Analyze Command

```bash
# Basic analysis
python logpulse.py analyze <logfile>

# With options
python logpulse.py analyze <logfile> \
  --format <apache|nginx|syslog|json|application> \
  --output <output_file> \
  --format-output <text|json|html> \
  --level <ERROR|WARNING|INFO|DEBUG> \
  --pattern <search_pattern> \
  --max-lines <number>
```

### Tail Command

```bash
# Show last 20 lines
python logpulse.py tail <logfile> --lines 20

# Follow with highlighting
python logpulse.py tail <logfile> --follow --highlight
```

### Stats Command

```bash
# Quick statistics
python logpulse.py stats <logfile>

# JSON output
python logpulse.py stats <logfile> --json
```

### Supported Log Formats

| Format | Example |
|--------|---------|
| **Application** | `2024-05-05 10:30:45 ERROR [main] Connection failed` |
| **Apache** | `192.168.1.1 - - [05/May/2024:10:30:45 +0000] "GET /api HTTP/1.1" 500 1234` |
| **Nginx** | `192.168.1.1 - user [05/May/2024:10:30:45 +0000] "GET /api HTTP/1.1" 200 1234 "-" "Mozilla"` |
| **Syslog** | `May  5 10:30:45 myhost myapp[1234]: Error message` |
| **JSON** | `{"timestamp": "2024-05-05T10:30:45", "level": "ERROR", "message": "Failed"}` |

### Built-in Pattern Detection

| Pattern | Description | Severity |
|---------|-------------|----------|
| `error` | Error messages | Error |
| `warning` | Warning messages | Warning |
| `timeout` | Timeout issues | Error |
| `memory` | Memory problems | Critical |
| `disk` | Disk space issues | Critical |
| `auth` | Authentication failures | Warning |
| `http_5xx` | HTTP 5xx errors | Error |
| `http_4xx` | HTTP 4xx errors | Warning |
| `stack_trace` | Stack traces | Error |
| `slow_query` | Slow queries | Warning |

## 💡 Design Philosophy

### Why Zero Dependencies?
LogPulse is designed to work in any environment without the hassle of dependency management. This makes it:
- **Easy to deploy** - Just copy the script
- **Secure** - No supply chain vulnerabilities
- **Fast** - No package installation needed
- **Reliable** - No version conflicts

### Architecture
```
LogPulse
├── LogParser      - Multi-format log parsing
├── PatternDetector - Built-in and custom patterns
├── AnomalyDetector - Statistical anomaly detection
├── LogPulseEngine  - Main analysis engine
└── ReportGenerator - Multi-format reporting
```

### Future Plans
- [ ] Real-time alerting with webhooks
- [ ] Machine learning-based anomaly detection
- [ ] Dashboard with live updates
- [ ] Distributed log aggregation
- [ ] Custom plugin system

## 📦 Deployment

### As a Standalone Script
```bash
# Just run it directly
python logpulse.py analyze /var/log/app.log
```

### As a Python Module
```python
from logpulse import LogPulseEngine

engine = LogPulseEngine()
result = engine.analyze_file('/var/log/app.log')

print(f"Total lines: {result.total_lines}")
print(f"Errors: {result.log_levels.get('ERROR', 0)}")
```

### System-wide Installation
```bash
# Install via pip (from source)
pip install -e .

# Now available as a command
logpulse analyze /var/log/app.log
```

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup
```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/logpulse.git
cd logpulse

# Run tests
python test_logpulse.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by LogPulse Team
</p>
