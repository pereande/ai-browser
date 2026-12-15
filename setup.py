#!/usr/bin/env python3
"""Setup script for AI-First Browser"""

from setuptools import setup, find_packages

setup(
    name="ai-browser",
    version="0.1.0",
    description="AI-First Browser for Linux - Visual-free web automation",
    author="AI Browser Team",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.4.0",
        "PyQt6-WebEngine>=6.4.0",
        "aiohttp>=3.8.0",
        "beautifulsoup4>=4.11.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "ai-browser=main:run_browser",
        ],
    },
)