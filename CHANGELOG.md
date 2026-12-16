# Changelog

All notable changes to the AI-First Browser project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-15

### Added
- **GUI Settings Dialog**: New configuration window accessible via ⚙️ button in toolbar
  - Generate API tokens with one click
  - Copy tokens to clipboard
  - View token usage information
- **Python Package Structure**: Reorganized code into `ai_browser/` package
  - `ai_browser/accessibility.py` - DOM accessibility tree extraction
  - `ai_browser/python_bridge.py` - Python execution integration
  - `ai_browser/__init__.py` - Package initialization
- **Headless API Mode**: Can run without Qt WebEngine for CI/testing environments

### Changed
- Updated to PyQt6>=6.7.0 (QAction now imported from QtGui module)
- Fixed asyncio subprocess timeout handling
- Updated JavaScript snapshot generation for better element discovery
- Reorganized project structure for proper Python packaging

### Fixed
- QAction import error for Qt6.12+ compatibility
- subprocess timeout error - timeout now passed to `communicate()` instead of `create_subprocess_exec()`
- Accessibility tree parsing tuple unpacking issue

### Tests
- 15/17 tests passing (88%)
- 2 tests require Qt WebEngine system libraries (sudo apt-get install qt6-base-dev qt6-webengine-dev)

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