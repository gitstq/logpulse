#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LogPulse - Lightweight Terminal Log Intelligent Analysis Engine
Setup configuration
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding='utf-8') if readme_path.exists() else ""

setup(
    name="logpulse",
    version="1.0.0",
    author="LogPulse Team",
    author_email="logpulse@example.com",
    description="Lightweight Terminal Log Intelligent Analysis Engine - Pattern detection, anomaly alerting, multi-format support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/logpulse",
    license="MIT",
    py_modules=["logpulse"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Logging",
        "Topic :: System :: Monitoring",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "logpulse=logpulse:main",
        ],
    },
    keywords="log analysis monitoring cli terminal anomaly detection pattern",
)
