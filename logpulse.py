#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LogPulse - Lightweight Terminal Log Intelligent Analysis Engine
A powerful CLI tool for log analysis, pattern detection, and anomaly alerting.
"""

__version__ = "1.0.0"
__author__ = "LogPulse Team"
__license__ = "MIT"

import os
import re
import sys
import json
import gzip
import argparse
import hashlib
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Set
from collections import defaultdict, Counter
from dataclasses import dataclass, field, asdict
from enum import Enum
import threading
import queue
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LogLevel(Enum):
    """Log level enumeration"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class LogFormat(Enum):
    """Supported log formats"""
    APACHE = "apache"
    NGINX = "nginx"
    SYSLOG = "syslog"
    JSON = "json"
    APPLICATION = "application"
    CUSTOM = "custom"


@dataclass
class LogEntry:
    """Represents a single log entry"""
    timestamp: Optional[datetime] = None
    level: LogLevel = LogLevel.UNKNOWN
    source: str = ""
    message: str = ""
    raw_line: str = ""
    line_number: int = 0
    file_path: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat() if self.timestamp else None
        result['level'] = self.level.value
        return result


@dataclass
class PatternMatch:
    """Represents a pattern match result"""
    pattern: str
    count: int
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    sample_lines: List[str] = field(default_factory=list)
    severity: str = "info"


@dataclass
class Anomaly:
    """Represents a detected anomaly"""
    anomaly_type: str
    severity: str
    description: str
    timestamp: datetime
    affected_entries: List[int] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnalysisResult:
    """Complete analysis result"""
    file_path: str
    total_lines: int
    processed_lines: int
    start_time: datetime
    end_time: datetime
    log_levels: Dict[str, int]
    patterns: List[PatternMatch]
    anomalies: List[Anomaly]
    time_distribution: Dict[str, int]
    top_sources: List[Tuple[str, int]]
    top_errors: List[Tuple[str, int]]
    processing_time: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'file_path': self.file_path,
            'total_lines': self.total_lines,
            'processed_lines': self.processed_lines,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat(),
            'log_levels': self.log_levels,
            'patterns': [
                {
                    'pattern': p.pattern,
                    'count': p.count,
                    'severity': p.severity,
                    'sample_lines': p.sample_lines[:5]
                }
                for p in self.patterns
            ],
            'anomalies': [
                {
                    'type': a.anomaly_type,
                    'severity': a.severity,
                    'description': a.description,
                    'timestamp': a.timestamp.isoformat()
                }
                for a in self.anomalies
            ],
            'time_distribution': self.time_distribution,
            'top_sources': self.top_sources,
            'top_errors': self.top_errors,
            'processing_time': self.processing_time
        }


class LogParser:
    """Multi-format log parser"""
    
    # Common log patterns
    PATTERNS = {
        'apache_combined': re.compile(
            r'^(?P<ip>[\d.]+)\s+-\s+(?P<user>\S+)\s+\[(?P<timestamp>[^\]]+)\]\s+'
            r'"(?P<method>\w+)\s+(?P<path>\S+)\s+(?P<protocol>[^"]+)"\s+'
            r'(?P<status>\d+)\s+(?P<size>\d+)'
        ),
        'nginx': re.compile(
            r'^(?P<ip>[\d.]+)\s+-\s+(?P<user>[^\[]+)\s+\[(?P<timestamp>[^\]]+)\]\s+'
            r'"(?P<method>\w+)\s+(?P<path>\S+)\s+(?P<protocol>[^"]+)"\s+'
            r'(?P<status>\d+)\s+(?P<size>\d+)\s+"(?P<referer>[^"]*)"\s+"(?P<agent>[^"]*)"'
        ),
        'syslog': re.compile(
            r'^(?P<timestamp>\w{3}\s+\d+\s+\d+:\d+:\d+)\s+(?P<host>\S+)\s+'
            r'(?P<process>[^\[]+)\[(?P<pid>\d+)\]:\s+(?P<message>.*)$'
        ),
        'application': re.compile(
            r'^(?P<timestamp>\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?)\s*'
            r'[\[\(]?(?P<level>\w+)[\]\)]?\s*[:\-]?\s*(?P<message>.*)$'
        ),
        'json': None,  # Handled separately
    }
    
    # Level mappings
    LEVEL_MAP = {
        'debug': LogLevel.DEBUG,
        'info': LogLevel.INFO,
        'warn': LogLevel.WARNING,
        'warning': LogLevel.WARNING,
        'error': LogLevel.ERROR,
        'err': LogLevel.ERROR,
        'critical': LogLevel.CRITICAL,
        'fatal': LogLevel.CRITICAL,
        'crit': LogLevel.CRITICAL,
    }
    
    # Timestamp formats
    TIMESTAMP_FORMATS = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M:%S.%f',
        '%Y-%m-%dT%H:%M:%S,%f',
        '%d/%b/%Y:%H:%M:%S %z',
        '%b %d %H:%M:%S',
        '%Y/%m/%d %H:%M:%S',
    ]
    
    def __init__(self, log_format: LogFormat = LogFormat.APPLICATION):
        self.log_format = log_format
    
    def parse_timestamp(self, ts_str: str) -> Optional[datetime]:
        """Parse timestamp string to datetime"""
        if not ts_str:
            return None
        
        ts_str = ts_str.strip()
        
        for fmt in self.TIMESTAMP_FORMATS:
            try:
                dt = datetime.strptime(ts_str, fmt)
                # Handle year for syslog format
                if dt.year == 1900:
                    dt = dt.replace(year=datetime.now().year)
                return dt
            except ValueError:
                continue
        
        return None
    
    def parse_level(self, level_str: str) -> LogLevel:
        """Parse log level string"""
        return self.LEVEL_MAP.get(level_str.lower(), LogLevel.UNKNOWN)
    
    def parse_line(self, line: str, line_number: int = 0, file_path: str = "") -> LogEntry:
        """Parse a single log line"""
        line = line.strip()
        entry = LogEntry(
            raw_line=line,
            line_number=line_number,
            file_path=file_path
        )
        
        if not line:
            return entry
        
        # Try JSON format first
        if line.startswith('{'):
            try:
                data = json.loads(line)
                entry.message = data.get('message', line)
                entry.level = self.parse_level(data.get('level', 'info'))
                entry.metadata = {k: v for k, v in data.items() 
                                 if k not in ['message', 'level', 'timestamp']}
                if 'timestamp' in data:
                    entry.timestamp = self.parse_timestamp(str(data['timestamp']))
                if 'source' in data:
                    entry.source = str(data['source'])
                return entry
            except json.JSONDecodeError:
                pass
        
        # Try application log format
        if 'application' in self.PATTERNS:
            match = self.PATTERNS['application'].match(line)
            if match:
                groups = match.groupdict()
                entry.timestamp = self.parse_timestamp(groups.get('timestamp', ''))
                entry.level = self.parse_level(groups.get('level', 'info'))
                entry.message = groups.get('message', line)
                return entry
        
        # Try syslog format
        match = self.PATTERNS['syslog'].match(line)
        if match:
            groups = match.groupdict()
            entry.timestamp = self.parse_timestamp(groups.get('timestamp', ''))
            entry.source = groups.get('host', '')
            entry.message = groups.get('message', '')
            entry.metadata['process'] = groups.get('process', '')
            entry.metadata['pid'] = groups.get('pid', '')
            return entry
        
        # Try Apache format
        match = self.PATTERNS['apache_combined'].match(line)
        if match:
            groups = match.groupdict()
            entry.timestamp = self.parse_timestamp(groups.get('timestamp', ''))
            entry.source = groups.get('ip', '')
            entry.message = f"{groups.get('method', '')} {groups.get('path', '')}"
            entry.metadata.update({
                'method': groups.get('method', ''),
                'path': groups.get('path', ''),
                'status': int(groups.get('status', 0)),
                'size': int(groups.get('size', 0)),
            })
            status = groups.get('status', '200')
            if status.startswith('5'):
                entry.level = LogLevel.ERROR
            elif status.startswith('4'):
                entry.level = LogLevel.WARNING
            else:
                entry.level = LogLevel.INFO
            return entry
        
        # Try Nginx format
        match = self.PATTERNS['nginx'].match(line)
        if match:
            groups = match.groupdict()
            entry.timestamp = self.parse_timestamp(groups.get('timestamp', ''))
            entry.source = groups.get('ip', '')
            entry.message = f"{groups.get('method', '')} {groups.get('path', '')}"
            entry.metadata.update({
                'method': groups.get('method', ''),
                'path': groups.get('path', ''),
                'status': int(groups.get('status', 0)),
                'size': int(groups.get('size', 0)),
                'referer': groups.get('referer', ''),
                'agent': groups.get('agent', ''),
            })
            status = groups.get('status', '200')
            if status.startswith('5'):
                entry.level = LogLevel.ERROR
            elif status.startswith('4'):
                entry.level = LogLevel.WARNING
            else:
                entry.level = LogLevel.INFO
            return entry
        
        # Fallback: detect level from message
        entry.message = line
        level_patterns = [
            (r'\b(ERROR|ERR)\b', LogLevel.ERROR),
            (r'\b(WARN|WARNING)\b', LogLevel.WARNING),
            (r'\b(INFO)\b', LogLevel.INFO),
            (r'\b(DEBUG)\b', LogLevel.DEBUG),
            (r'\b(CRITICAL|FATAL|CRIT)\b', LogLevel.CRITICAL),
        ]
        for pattern, level in level_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                entry.level = level
                break
        
        return entry


class PatternDetector:
    """Detect patterns in log entries"""
    
    # Built-in patterns for common issues
    BUILTIN_PATTERNS = {
        'error': {
            'pattern': r'\b(error|exception|failed|failure)\b',
            'severity': 'error',
            'description': 'Error messages'
        },
        'warning': {
            'pattern': r'\b(warn|warning|deprecated)\b',
            'severity': 'warning',
            'description': 'Warning messages'
        },
        'timeout': {
            'pattern': r'\b(timeout|timed out|connection.*refused)\b',
            'severity': 'error',
            'description': 'Timeout issues'
        },
        'memory': {
            'pattern': r'\b(out of memory|memory.*error|oom|memory.*exceeded)\b',
            'severity': 'critical',
            'description': 'Memory issues'
        },
        'disk': {
            'pattern': r'\b(disk.*full|no space|storage.*error)\b',
            'severity': 'critical',
            'description': 'Disk space issues'
        },
        'auth': {
            'pattern': r'\b(authentication.*failed|login.*failed|invalid.*password|access denied)\b',
            'severity': 'warning',
            'description': 'Authentication issues'
        },
        'http_5xx': {
            'pattern': r'\bstatus["\s:=]+5\d{2}\b',
            'severity': 'error',
            'description': 'HTTP 5xx errors'
        },
        'http_4xx': {
            'pattern': r'\bstatus["\s:=]+4\d{2}\b',
            'severity': 'warning',
            'description': 'HTTP 4xx errors'
        },
        'stack_trace': {
            'pattern': r'\b(at\s+\S+\.\S+\(|Traceback|Exception:\s*\w+)',
            'severity': 'error',
            'description': 'Stack traces'
        },
        'slow_query': {
            'pattern': r'\b(slow.*query|query.*took.*\d+ms|execution.*time.*exceeded)\b',
            'severity': 'warning',
            'description': 'Slow queries'
        },
    }
    
    def __init__(self, custom_patterns: Optional[Dict[str, str]] = None):
        self.patterns = dict(self.BUILTIN_PATTERNS)
        if custom_patterns:
            for name, pattern in custom_patterns.items():
                self.patterns[name] = {
                    'pattern': pattern,
                    'severity': 'info',
                    'description': f'Custom pattern: {name}'
                }
        
        # Compile patterns
        self.compiled = {}
        for name, config in self.patterns.items():
            try:
                self.compiled[name] = re.compile(config['pattern'], re.IGNORECASE)
            except re.error:
                logger.warning(f"Invalid pattern: {name}")
    
    def detect(self, entry: LogEntry) -> List[str]:
        """Detect patterns in a log entry"""
        matches = []
        text = entry.message + " " + entry.raw_line
        
        for name, pattern in self.compiled.items():
            if pattern.search(text):
                matches.append(name)
        
        return matches


class AnomalyDetector:
    """Detect anomalies in log data"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.error_rate_threshold = self.config.get('error_rate_threshold', 0.1)
        self.burst_threshold = self.config.get('burst_threshold', 10)
        self.time_window = self.config.get('time_window', 60)  # seconds
        
        # State tracking
        self.error_counts: Dict[str, List[Tuple[datetime, int]]] = defaultdict(list)
        self.level_counts: Dict[str, int] = defaultdict(int)
        self.message_hashes: Dict[str, int] = defaultdict(int)
    
    def detect_burst(self, entries: List[LogEntry]) -> List[Anomaly]:
        """Detect burst patterns"""
        anomalies = []
        
        # Group by time window
        time_groups: Dict[str, int] = defaultdict(int)
        for entry in entries:
            if entry.timestamp:
                key = entry.timestamp.strftime('%Y-%m-%d %H:%M')
                time_groups[key] += 1
        
        # Find bursts
        avg = sum(time_groups.values()) / max(len(time_groups), 1)
        threshold = max(avg * 3, self.burst_threshold)
        
        for time_key, count in time_groups.items():
            if count > threshold:
                anomalies.append(Anomaly(
                    anomaly_type='burst',
                    severity='warning',
                    description=f'Log burst detected: {count} entries in {time_key} (avg: {avg:.1f})',
                    timestamp=datetime.strptime(time_key, '%Y-%m-%d %H:%M'),
                    details={'count': count, 'average': avg, 'threshold': threshold}
                ))
        
        return anomalies
    
    def detect_error_spike(self, entries: List[LogEntry]) -> List[Anomaly]:
        """Detect error rate spikes"""
        anomalies = []
        
        if not entries:
            return anomalies
        
        error_count = sum(1 for e in entries if e.level in [LogLevel.ERROR, LogLevel.CRITICAL])
        error_rate = error_count / len(entries)
        
        if error_rate > self.error_rate_threshold:
            anomalies.append(Anomaly(
                anomaly_type='error_spike',
                severity='critical' if error_rate > 0.3 else 'warning',
                description=f'High error rate: {error_rate*100:.1f}% ({error_count}/{len(entries)} entries)',
                timestamp=datetime.now(),
                details={'error_rate': error_rate, 'error_count': error_count, 'total': len(entries)}
            ))
        
        return anomalies
    
    def detect_repeated_errors(self, entries: List[LogEntry]) -> List[Anomaly]:
        """Detect repeated error patterns"""
        anomalies = []
        
        # Hash error messages
        error_hashes: Dict[str, List[LogEntry]] = defaultdict(list)
        for entry in entries:
            if entry.level in [LogLevel.ERROR, LogLevel.CRITICAL]:
                # Create a simplified hash of the message
                msg_hash = hashlib.md5(
                    re.sub(r'\d+', 'N', entry.message).encode()
                ).hexdigest()[:8]
                error_hashes[msg_hash].append(entry)
        
        # Find repeated errors
        for msg_hash, error_entries in error_hashes.items():
            if len(error_entries) >= 5:
                sample = error_entries[0].message[:100]
                anomalies.append(Anomaly(
                    anomaly_type='repeated_error',
                    severity='warning',
                    description=f'Repeated error pattern ({len(error_entries)} times): {sample}...',
                    timestamp=error_entries[0].timestamp or datetime.now(),
                    affected_entries=[e.line_number for e in error_entries[:10]],
                    details={'count': len(error_entries), 'sample': sample}
                ))
        
        return anomalies
    
    def detect(self, entries: List[LogEntry]) -> List[Anomaly]:
        """Run all anomaly detection"""
        anomalies = []
        anomalies.extend(self.detect_burst(entries))
        anomalies.extend(self.detect_error_spike(entries))
        anomalies.extend(self.detect_repeated_errors(entries))
        return anomalies


class LogPulseEngine:
    """Main LogPulse analysis engine"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.parser = LogParser()
        self.pattern_detector = PatternDetector(
            self.config.get('custom_patterns', {})
        )
        self.anomaly_detector = AnomalyDetector(
            self.config.get('anomaly_config', {})
        )
    
    def read_file(self, file_path: str) -> List[str]:
        """Read log file (supports gzip)"""
        lines = []
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if path.suffix == '.gz':
            with gzip.open(path, 'rt', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        else:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        
        return lines
    
    def analyze_file(self, file_path: str, 
                    max_lines: Optional[int] = None,
                    filters: Optional[Dict[str, Any]] = None) -> AnalysisResult:
        """Analyze a log file"""
        start_time = datetime.now()
        
        # Read file
        lines = self.read_file(file_path)
        total_lines = len(lines)
        
        if max_lines:
            lines = lines[:max_lines]
        
        # Parse entries
        entries: List[LogEntry] = []
        for i, line in enumerate(lines):
            entry = self.parser.parse_line(line, i + 1, file_path)
            
            # Apply filters
            if filters:
                if 'level' in filters and entry.level.value != filters['level']:
                    continue
                if 'pattern' in filters and filters['pattern'].lower() not in entry.message.lower():
                    continue
                if 'start_time' in filters and entry.timestamp:
                    if entry.timestamp < filters['start_time']:
                        continue
                if 'end_time' in filters and entry.timestamp:
                    if entry.timestamp > filters['end_time']:
                        continue
            
            entries.append(entry)
        
        # Analyze patterns
        pattern_matches: Dict[str, PatternMatch] = {}
        for entry in entries:
            matches = self.pattern_detector.detect(entry)
            for match in matches:
                if match not in pattern_matches:
                    pattern_matches[match] = PatternMatch(
                        pattern=match,
                        count=0,
                        severity=self.pattern_detector.patterns[match]['severity']
                    )
                pattern_matches[match].count += 1
                if not pattern_matches[match].first_seen:
                    pattern_matches[match].first_seen = entry.timestamp
                pattern_matches[match].last_seen = entry.timestamp
                if len(pattern_matches[match].sample_lines) < 5:
                    pattern_matches[match].sample_lines.append(entry.raw_line[:200])
        
        # Detect anomalies
        anomalies = self.anomaly_detector.detect(entries)
        
        # Calculate statistics
        log_levels: Dict[str, int] = defaultdict(int)
        time_distribution: Dict[str, int] = defaultdict(int)
        source_counter: Counter = Counter()
        error_counter: Counter = Counter()
        
        for entry in entries:
            log_levels[entry.level.value] += 1
            
            if entry.timestamp:
                hour_key = entry.timestamp.strftime('%Y-%m-%d %H')
                time_distribution[hour_key] += 1
            
            if entry.source:
                source_counter[entry.source] += 1
            
            if entry.level in [LogLevel.ERROR, LogLevel.CRITICAL]:
                error_counter[entry.message[:100]] += 1
        
        end_time = datetime.now()
        
        return AnalysisResult(
            file_path=file_path,
            total_lines=total_lines,
            processed_lines=len(entries),
            start_time=start_time,
            end_time=end_time,
            log_levels=dict(log_levels),
            patterns=list(pattern_matches.values()),
            anomalies=anomalies,
            time_distribution=dict(time_distribution),
            top_sources=source_counter.most_common(10),
            top_errors=error_counter.most_common(10),
            processing_time=(end_time - start_time).total_seconds()
        )


class ReportGenerator:
    """Generate reports in various formats"""
    
    @staticmethod
    def generate_text(result: AnalysisResult) -> str:
        """Generate text report"""
        lines = [
            "=" * 60,
            "LogPulse Analysis Report",
            "=" * 60,
            "",
            f"File: {result.file_path}",
            f"Total Lines: {result.total_lines}",
            f"Processed Lines: {result.processed_lines}",
            f"Processing Time: {result.processing_time:.2f}s",
            "",
            "-" * 40,
            "Log Level Distribution",
            "-" * 40,
        ]
        
        for level, count in sorted(result.log_levels.items()):
            pct = (count / max(result.processed_lines, 1)) * 100
            bar = "█" * int(pct / 2)
            lines.append(f"  {level:12} {count:8} {pct:5.1f}% {bar}")
        
        if result.patterns:
            lines.extend([
                "",
                "-" * 40,
                "Detected Patterns",
                "-" * 40,
            ])
            for p in sorted(result.patterns, key=lambda x: x.count, reverse=True):
                lines.append(f"  [{p.severity:8}] {p.pattern}: {p.count} matches")
        
        if result.anomalies:
            lines.extend([
                "",
                "-" * 40,
                "Anomalies Detected",
                "-" * 40,
            ])
            for a in result.anomalies:
                lines.append(f"  [{a.severity:8}] {a.anomaly_type}: {a.description}")
        
        if result.top_errors:
            lines.extend([
                "",
                "-" * 40,
                "Top Errors",
                "-" * 40,
            ])
            for msg, count in result.top_errors[:5]:
                lines.append(f"  [{count:4}] {msg[:50]}...")
        
        lines.extend([
            "",
            "=" * 60,
            f"Report generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
        ])
        
        return "\n".join(lines)
    
    @staticmethod
    def generate_json(result: AnalysisResult) -> str:
        """Generate JSON report"""
        return json.dumps(result.to_dict(), indent=2, default=str)
    
    @staticmethod
    def generate_html(result: AnalysisResult) -> str:
        """Generate HTML report"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>LogPulse Report - {result.file_path}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }}
        h2 {{ color: #555; margin-top: 30px; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }}
        .stat-card {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; text-align: center; }}
        .stat-value {{ font-size: 2em; font-weight: bold; }}
        .stat-label {{ font-size: 0.9em; opacity: 0.9; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f8f9fa; font-weight: 600; }}
        tr:hover {{ background: #f5f5f5; }}
        .badge {{ padding: 4px 8px; border-radius: 4px; font-size: 0.85em; font-weight: 500; }}
        .badge-error {{ background: #fee; color: #c00; }}
        .badge-warning {{ background: #fef3cd; color: #856404; }}
        .badge-info {{ background: #e7f3ff; color: #0056b3; }}
        .badge-critical {{ background: #f8d7da; color: #721c24; }}
        .progress-bar {{ background: #e0e0e0; border-radius: 4px; overflow: hidden; height: 20px; }}
        .progress-fill {{ height: 100%; transition: width 0.3s; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 LogPulse Analysis Report</h1>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{result.total_lines:,}</div>
                <div class="stat-label">Total Lines</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{result.processed_lines:,}</div>
                <div class="stat-label">Processed Lines</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{result.processing_time:.2f}s</div>
                <div class="stat-label">Processing Time</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{len(result.anomalies)}</div>
                <div class="stat-label">Anomalies Found</div>
            </div>
        </div>
        
        <h2>📈 Log Level Distribution</h2>
        <table>
            <tr><th>Level</th><th>Count</th><th>Percentage</th><th>Distribution</th></tr>
"""
        
        for level, count in sorted(result.log_levels.items()):
            pct = (count / max(result.processed_lines, 1)) * 100
            color = {'ERROR': '#dc3545', 'WARNING': '#ffc107', 'CRITICAL': '#721c24'}.get(level, '#28a745')
            html += f"""            <tr>
                <td><span class="badge badge-{level.lower()}">{level}</span></td>
                <td>{count:,}</td>
                <td>{pct:.1f}%</td>
                <td><div class="progress-bar"><div class="progress-fill" style="width: {pct}%; background: {color};"></div></div></td>
            </tr>
"""
        
        html += """        </table>
"""
        
        if result.patterns:
            html += """        <h2>🔍 Detected Patterns</h2>
        <table>
            <tr><th>Pattern</th><th>Severity</th><th>Count</th><th>Sample</th></tr>
"""
            for p in sorted(result.patterns, key=lambda x: x.count, reverse=True)[:10]:
                sample = p.sample_lines[0][:50] if p.sample_lines else "N/A"
                html += f"""            <tr>
                <td>{p.pattern}</td>
                <td><span class="badge badge-{p.severity}">{p.severity}</span></td>
                <td>{p.count:,}</td>
                <td><code>{sample}...</code></td>
            </tr>
"""
            html += "        </table>\n"
        
        if result.anomalies:
            html += """        <h2>⚠️ Anomalies Detected</h2>
        <table>
            <tr><th>Type</th><th>Severity</th><th>Description</th></tr>
"""
            for a in result.anomalies:
                html += f"""            <tr>
                <td>{a.anomaly_type}</td>
                <td><span class="badge badge-{a.severity}">{a.severity}</span></td>
                <td>{a.description}</td>
            </tr>
"""
            html += "        </table>\n"
        
        html += f"""
        <p style="color: #666; margin-top: 40px; text-align: center;">
            Report generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by LogPulse v{__version__}
        </p>
    </div>
</body>
</html>"""
        
        return html


class LogPulseCLI:
    """Command-line interface for LogPulse"""
    
    def __init__(self):
        self.engine = LogPulseEngine()
    
    def create_parser(self) -> argparse.ArgumentParser:
        """Create argument parser"""
        parser = argparse.ArgumentParser(
            prog='logpulse',
            description='LogPulse - Lightweight Terminal Log Intelligent Analysis Engine',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  logpulse analyze /var/log/app.log
  logpulse analyze /var/log/nginx.log --format nginx --output report.html
  logpulse analyze /var/log/syslog --level ERROR --pattern "timeout"
  logpulse tail /var/log/app.log --follow
  logpulse stats /var/log/app.log
            """
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Analyze command
        analyze_parser = subparsers.add_parser('analyze', help='Analyze log file')
        analyze_parser.add_argument('file', help='Log file path (supports .gz)')
        analyze_parser.add_argument('--format', '-f', choices=['apache', 'nginx', 'syslog', 'json', 'application'],
                                   default='application', help='Log format')
        analyze_parser.add_argument('--output', '-o', help='Output file path')
        analyze_parser.add_argument('--format-output', choices=['text', 'json', 'html'],
                                   default='text', help='Output format')
        analyze_parser.add_argument('--level', '-l', help='Filter by log level')
        analyze_parser.add_argument('--pattern', '-p', help='Filter by pattern')
        analyze_parser.add_argument('--max-lines', '-m', type=int, help='Maximum lines to process')
        analyze_parser.add_argument('--watch', '-w', action='store_true', help='Watch for changes')
        
        # Tail command
        tail_parser = subparsers.add_parser('tail', help='Tail log file with analysis')
        tail_parser.add_argument('file', help='Log file path')
        tail_parser.add_argument('--follow', '-f', action='store_true', help='Follow file changes')
        tail_parser.add_argument('--lines', '-n', type=int, default=10, help='Number of lines to show')
        tail_parser.add_argument('--highlight', action='store_true', help='Highlight errors and warnings')
        
        # Stats command
        stats_parser = subparsers.add_parser('stats', help='Show log statistics')
        stats_parser.add_argument('file', help='Log file path')
        stats_parser.add_argument('--json', action='store_true', help='Output as JSON')
        
        # Version
        parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
        
        return parser
    
    def cmd_analyze(self, args):
        """Execute analyze command"""
        try:
            filters = {}
            if args.level:
                filters['level'] = args.level.upper()
            if args.pattern:
                filters['pattern'] = args.pattern
            
            result = self.engine.analyze_file(
                args.file,
                max_lines=args.max_lines,
                filters=filters
            )
            
            # Generate report
            if args.format_output == 'json':
                output = ReportGenerator.generate_json(result)
            elif args.format_output == 'html':
                output = ReportGenerator.generate_html(result)
            else:
                output = ReportGenerator.generate_text(result)
            
            # Write output
            if args.output:
                Path(args.output).write_text(output, encoding='utf-8')
                print(f"Report saved to: {args.output}")
            else:
                print(output)
            
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Analysis error: {e}", file=sys.stderr)
            sys.exit(1)
    
    def cmd_tail(self, args):
        """Execute tail command"""
        try:
            lines = self.engine.read_file(args.file)
            lines = lines[-args.lines:]
            
            for line in lines:
                entry = self.engine.parser.parse_line(line)
                
                if args.highlight:
                    if entry.level == LogLevel.ERROR:
                        print(f"\033[91m{line.rstrip()}\033[0m")
                    elif entry.level == LogLevel.WARNING:
                        print(f"\033[93m{line.rstrip()}\033[0m")
                    elif entry.level == LogLevel.CRITICAL:
                        print(f"\033[101m{line.rstrip()}\033[0m")
                    else:
                        print(line.rstrip())
                else:
                    print(line.rstrip())
            
            if args.follow:
                print("\n--- Following file (Ctrl+C to stop) ---")
                # Simple follow implementation
                last_size = Path(args.file).stat().st_size
                while True:
                    time.sleep(1)
                    current_size = Path(args.file).stat().st_size
                    if current_size > last_size:
                        with open(args.file, 'r') as f:
                            f.seek(last_size)
                            new_content = f.read()
                            for line in new_content.splitlines():
                                entry = self.engine.parser.parse_line(line)
                                if args.highlight:
                                    if entry.level == LogLevel.ERROR:
                                        print(f"\033[91m{line}\033[0m")
                                    elif entry.level == LogLevel.WARNING:
                                        print(f"\033[93m{line}\033[0m")
                                    else:
                                        print(line)
                                else:
                                    print(line)
                        last_size = current_size
        
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        except KeyboardInterrupt:
            print("\nStopped.")
    
    def cmd_stats(self, args):
        """Execute stats command"""
        try:
            result = self.engine.analyze_file(args.file)
            
            if args.json:
                stats = {
                    'file': result.file_path,
                    'total_lines': result.total_lines,
                    'processed_lines': result.processed_lines,
                    'log_levels': result.log_levels,
                    'anomalies_count': len(result.anomalies),
                    'processing_time': result.processing_time
                }
                print(json.dumps(stats, indent=2))
            else:
                print(f"File: {result.file_path}")
                print(f"Total Lines: {result.total_lines:,}")
                print(f"Processed Lines: {result.processed_lines:,}")
                print(f"Processing Time: {result.processing_time:.2f}s")
                print(f"Anomalies Found: {len(result.anomalies)}")
                print("\nLog Level Distribution:")
                for level, count in sorted(result.log_levels.items()):
                    pct = (count / max(result.processed_lines, 1)) * 100
                    print(f"  {level:12} {count:8} ({pct:5.1f}%)")
        
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    def run(self, args=None):
        """Run CLI"""
        parser = self.create_parser()
        args = parser.parse_args(args)
        
        if not args.command:
            parser.print_help()
            return
        
        if args.command == 'analyze':
            self.cmd_analyze(args)
        elif args.command == 'tail':
            self.cmd_tail(args)
        elif args.command == 'stats':
            self.cmd_stats(args)


def main():
    """Main entry point"""
    cli = LogPulseCLI()
    cli.run()


if __name__ == '__main__':
    main()
