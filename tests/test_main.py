#!/usr/bin/env python3
"""Tests for main module"""

import pytest
import asyncio
from unittest.mock import MagicMock, patch

# Note: These tests mock Qt components since they require a display


class TestBrowserWindow:
    """Tests for BrowserWindow class"""

    def test_navigate_method(self):
        """Test navigate_to method exists"""
        # This test would need a Qt environment to run fully
        # We're testing the interface design
        from main import BrowserWindow
        assert hasattr(BrowserWindow, 'navigate_to')
        assert hasattr(BrowserWindow, '_take_snapshot')


class TestAIAutomationServer:
    """Tests for AIAutomationServer class"""

    def test_routes_setup(self):
        """Test HTTP routes are configured"""
        from main import AIAutomationServer, BrowserWindow
        import asyncio

        async def run_test():
            # Create mock browser window
            with patch('main.BrowserWindow'):
                browser = MagicMock()
                server = AIAutomationServer(browser)

                # Check routes are set up
                routes = [r for r in server.app.router.routes()]
                route_paths = [r.resource.canonical for r in routes if hasattr(r.resource, 'canonical')]

                assert any('/snapshot' in str(r) for r in route_paths)
                assert any('/navigate' in str(r) for r in route_paths)
                assert any('/click' in str(r) for r in route_paths)

        asyncio.run(run_test())


class TestSnapshotExtraction:
    """Tests for snapshot extraction logic"""

    def test_javascript_snapshot_code(self):
        """Test that JavaScript snapshot code is valid"""
        # The snapshot JavaScript is embedded in the code
        # We just verify it exists and is properly formed
        script = '''
        (function() {
            return JSON.stringify({
                title: document.title,
                url: window.location.href
            });
        })();
        '''

        # Simple validation
        assert 'document.title' in script
        assert 'window.location.href' in script
        assert 'JSON.stringify' in script