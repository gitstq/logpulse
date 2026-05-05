#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LogPulse Test Suite
"""

import os
import sys
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from logpulse import (
    LogPulseEngine, LogParser, PatternDetector, AnomalyDetector,
    LogEntry, LogLevel, LogFormat, ReportGenerator
)


class TestLogParser(unittest.TestCase):
    """Test LogParser class"""
    
    def setUp(self):
        self.parser = LogParser()
    
    def test_parse_application_log(self):
        """Test parsing application log format"""
        line = "2024-05-05 10:30:45 ERROR [main] Connection failed to database"
        entry = self.parser.parse_line(line)
        
        self.assertIsNotNone(entry.timestamp)
        self.assertEqual(entry.level, LogLevel.ERROR)
        self.assertIn("Connection failed", entry.message)
    
    def test_parse_json_log(self):
        """Test parsing JSON log format"""
        line = '{"timestamp": "2024-05-05T10:30:45", "level": "ERROR", "message": "Test error"}'
        entry = self.parser.parse_line(line)
        
        self.assertEqual(entry.level, LogLevel.ERROR)
        self.assertEqual(entry.message, "Test error")
    
    def test_parse_apache_log(self):
        """Test parsing Apache combined log format"""
        line = '192.168.1.1 - - [05/May/2024:10:30:45 +0000] "GET /api/users HTTP/1.1" 500 1234'
        entry = self.parser.parse_line(line)
        
        self.assertEqual(entry.source, "192.168.1.1")
        self.assertEqual(entry.level, LogLevel.ERROR)
        self.assertEqual(entry.metadata.get('status'), 500)
    
    def test_parse_syslog(self):
        """Test parsing syslog format"""
        line = "May  5 10:30:45 myhost myapp[1234]: Some error message"
        entry = self.parser.parse_line(line)
        
        self.assertEqual(entry.source, "myhost")
        self.assertIn("error message", entry.message)
    
    def test_level_detection(self):
        """Test automatic level detection"""
        test_cases = [
            ("This is an ERROR message", LogLevel.ERROR),
            ("WARNING: something happened", LogLevel.WARNING),
            ("INFO: normal operation", LogLevel.INFO),
            ("CRITICAL failure", LogLevel.CRITICAL),
        ]
        
        for line, expected_level in test_cases:
            entry = self.parser.parse_line(line)
            self.assertEqual(entry.level, expected_level, f"Failed for: {line}")


class TestPatternDetector(unittest.TestCase):
    """Test PatternDetector class"""
    
    def setUp(self):
        self.detector = PatternDetector()
    
    def test_detect_error_pattern(self):
        """Test error pattern detection"""
        entry = LogEntry(message="Connection ERROR occurred", level=LogLevel.ERROR)
        matches = self.detector.detect(entry)
        
        self.assertIn('error', matches)
    
    def test_detect_timeout_pattern(self):
        """Test timeout pattern detection"""
        entry = LogEntry(message="Request timed out after 30s")
        matches = self.detector.detect(entry)
        
        self.assertIn('timeout', matches)
    
    def test_detect_memory_pattern(self):
        """Test memory issue pattern detection"""
        entry = LogEntry(message="Out of memory error")
        matches = self.detector.detect(entry)
        
        self.assertIn('memory', matches)
    
    def test_custom_pattern(self):
        """Test custom pattern detection"""
        detector = PatternDetector({'custom': r'\bCUSTOM_\w+\b'})
        entry = LogEntry(message="Found CUSTOM_ERROR in log")
        matches = detector.detect(entry)
        
        self.assertIn('custom', matches)


class TestAnomalyDetector(unittest.TestCase):
    """Test AnomalyDetector class"""
    
    def setUp(self):
        self.detector = AnomalyDetector()
    
    def test_detect_error_spike(self):
        """Test error spike detection"""
        entries = [
            LogEntry(message=f"Error {i}", level=LogLevel.ERROR)
            for i in range(20)
        ]
        anomalies = self.detector.detect_error_spike(entries)
        
        self.assertTrue(len(anomalies) > 0)
        self.assertEqual(anomalies[0].anomaly_type, 'error_spike')
    
    def test_detect_repeated_errors(self):
        """Test repeated error detection"""
        entries = [
            LogEntry(message="Same error message 123", level=LogLevel.ERROR)
            for i in range(10)
        ]
        anomalies = self.detector.detect_repeated_errors(entries)
        
        self.assertTrue(len(anomalies) > 0)
        self.assertEqual(anomalies[0].anomaly_type, 'repeated_error')


class TestLogPulseEngine(unittest.TestCase):
    """Test LogPulseEngine class"""
    
    def setUp(self):
        self.engine = LogPulseEngine()
        self.test_log = tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False)
        
        # Write test log entries
        test_entries = [
            '2024-05-05 10:30:45 INFO [main] Application started',
            '2024-05-05 10:30:46 DEBUG [main] Loading configuration',
            '2024-05-05 10:30:47 ERROR [db] Connection failed to database',
            '2024-05-05 10:30:48 WARNING [cache] Cache miss rate high',
            '2024-05-05 10:30:49 ERROR [db] Connection timeout',
            '2024-05-05 10:30:50 CRITICAL [system] Out of memory',
            '{"timestamp": "2024-05-05T10:30:51", "level": "ERROR", "message": "JSON error"}',
            '192.168.1.1 - - [05/May/2024:10:30:52 +0000] "GET /api HTTP/1.1" 500 100',
        ]
        
        for entry in test_entries:
            self.test_log.write(entry + '\n')
        self.test_log.close()
    
    def tearDown(self):
        os.unlink(self.test_log.name)
    
    def test_analyze_file(self):
        """Test file analysis"""
        result = self.engine.analyze_file(self.test_log.name)
        
        self.assertEqual(result.total_lines, 8)
        self.assertEqual(result.processed_lines, 8)
        self.assertIn('ERROR', result.log_levels)
        self.assertTrue(result.processing_time > 0)
    
    def test_filter_by_level(self):
        """Test filtering by log level"""
        result = self.engine.analyze_file(
            self.test_log.name,
            filters={'level': 'ERROR'}
        )
        
        self.assertTrue(all(l in ['ERROR', 'CRITICAL', 'UNKNOWN'] for l in result.log_levels.keys()))
    
    def test_pattern_detection(self):
        """Test pattern detection in analysis"""
        result = self.engine.analyze_file(self.test_log.name)
        
        # Should detect error and memory patterns
        pattern_names = [p.pattern for p in result.patterns]
        self.assertIn('error', pattern_names)


class TestReportGenerator(unittest.TestCase):
    """Test ReportGenerator class"""
    
    def test_generate_text_report(self):
        """Test text report generation"""
        from logpulse import AnalysisResult
        
        result = AnalysisResult(
            file_path="/test/app.log",
            total_lines=100,
            processed_lines=100,
            start_time=datetime.now(),
            end_time=datetime.now(),
            log_levels={'INFO': 80, 'ERROR': 15, 'WARNING': 5},
            patterns=[],
            anomalies=[],
            time_distribution={},
            top_sources=[],
            top_errors=[]
        )
        
        report = ReportGenerator.generate_text(result)
        
        self.assertIn('LogPulse Analysis Report', report)
        self.assertIn('INFO', report)
        self.assertIn('ERROR', report)
    
    def test_generate_json_report(self):
        """Test JSON report generation"""
        from logpulse import AnalysisResult
        
        result = AnalysisResult(
            file_path="/test/app.log",
            total_lines=100,
            processed_lines=100,
            start_time=datetime.now(),
            end_time=datetime.now(),
            log_levels={'INFO': 80},
            patterns=[],
            anomalies=[],
            time_distribution={},
            top_sources=[],
            top_errors=[]
        )
        
        report = ReportGenerator.generate_json(result)
        data = json.loads(report)
        
        self.assertEqual(data['file_path'], '/test/app.log')
        self.assertEqual(data['total_lines'], 100)
    
    def test_generate_html_report(self):
        """Test HTML report generation"""
        from logpulse import AnalysisResult
        
        result = AnalysisResult(
            file_path="/test/app.log",
            total_lines=100,
            processed_lines=100,
            start_time=datetime.now(),
            end_time=datetime.now(),
            log_levels={'INFO': 80},
            patterns=[],
            anomalies=[],
            time_distribution={},
            top_sources=[],
            top_errors=[]
        )
        
        report = ReportGenerator.generate_html(result)
        
        self.assertIn('<!DOCTYPE html>', report)
        self.assertIn('LogPulse Analysis Report', report)


class TestCLI(unittest.TestCase):
    """Test CLI functionality"""
    
    def test_cli_import(self):
        """Test CLI can be imported"""
        from logpulse import LogPulseCLI
        
        cli = LogPulseCLI()
        parser = cli.create_parser()
        
        self.assertIsNotNone(parser)


def run_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestLogParser))
    suite.addTests(loader.loadTestsFromTestCase(TestPatternDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestAnomalyDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestLogPulseEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestReportGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestCLI))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
