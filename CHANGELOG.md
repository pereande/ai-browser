# Changelog

All notable changes to the AI-First Browser project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-15

### Added
- Initial release of AI-First Browser
- Qt WebEngine-based browser window with navigation controls
- Accessibility tree extraction from DOM
- HTTP REST API for AI automation:
  - GET /snapshot - Get page accessibility tree
  - POST /navigate - Navigate to URL
  - POST /click - Click element by ID
  - POST /fill - Fill form fields
  - POST /evaluate - Execute JavaScript
- Python execution bridge for code evaluation
- Basic tests for accessibility, Python bridge, and main modules
- Documentation and usage examples

### Features
- Visual-free navigation using ARIA accessibility tree
- Programmatic element targeting by accessibility ID
- Full web browsing capability
- Python code execution support