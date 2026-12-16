# Changelog

All notable changes to the AI-First Browser project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Add a graphical API-token settings dialog with copy, visibility, and rotation controls.
- Persist API tokens in a private per-user config file; migrate an existing environment token on first launch.
- Move accessibility and Python bridge modules into the `ai_browser` package with root compatibility shims.

### Security
- Bind the API to loopback and require a bearer token of at least 32 characters.
- Store the API token with owner-only permissions and update the live API server when rotating it.
- Restrict API navigation to HTTP(S) and safely encode values passed to page JavaScript.
- Stop returning filled form values in API responses.

### Fixed
- Repair the browser entry point, snapshot element IDs, and snapshot JSON response.
- Correct the accessibility tree parser and Python package metadata.
- Run the aiohttp server alongside the Qt event loop.
- Fix subprocess timeouts and reject invalid package names in the experimental Python bridge.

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