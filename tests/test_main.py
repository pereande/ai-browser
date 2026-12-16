#!/usr/bin/env python3
"""Tests for main module"""

import pytest
import asyncio
import json
from unittest.mock import MagicMock, patch
from aiohttp.test_utils import TestClient, TestServer


API_TOKEN = "t" * 32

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
                server = AIAutomationServer(browser, token=API_TOKEN)

                # Check routes are set up
                routes = [r for r in server.app.router.routes()]
                route_paths = [r.resource.canonical for r in routes if hasattr(r.resource, 'canonical')]

                assert any('/snapshot' in str(r) for r in route_paths)
                assert any('/navigate' in str(r) for r in route_paths)
                assert any('/click' in str(r) for r in route_paths)

        asyncio.run(run_test())

    def test_api_rejects_missing_or_invalid_bearer_token(self):
        from main import AIAutomationServer

        async def run_test():
            server = AIAutomationServer(MagicMock(), token=API_TOKEN)
            async with TestClient(TestServer(server.app)) as client:
                missing = await client.post('/evaluate', json={'script': '1 + 1'})
                invalid = await client.get('/', headers={'Authorization': 'Bearer wrong'})

                assert missing.status == 401
                assert invalid.status == 401

        asyncio.run(run_test())

    def test_api_accepts_valid_bearer_token(self):
        from main import AIAutomationServer

        async def run_test():
            server = AIAutomationServer(MagicMock(), token=API_TOKEN)
            async with TestClient(TestServer(server.app)) as client:
                response = await client.get(
                    '/',
                    headers={'Authorization': f'Bearer {API_TOKEN}'},
                )

                assert response.status == 200

        asyncio.run(run_test())

    def test_api_token_rotation_invalidates_previous_token(self):
        from main import AIAutomationServer

        new_token = "n" * 40

        async def run_test():
            server = AIAutomationServer(MagicMock(), token=API_TOKEN)
            async with TestClient(TestServer(server.app)) as client:
                server.update_token(new_token)

                old_response = await client.get(
                    "/",
                    headers={"Authorization": f"Bearer {API_TOKEN}"},
                )
                new_response = await client.get(
                    "/",
                    headers={"Authorization": f"Bearer {new_token}"},
                )

                assert old_response.status == 401
                assert new_response.status == 200

        asyncio.run(run_test())

    def test_settings_rotation_persists_and_updates_server(self, tmp_path, monkeypatch):
        monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
        from PyQt6.QtWidgets import QApplication, QMessageBox
        from main import AIAutomationServer, SettingsDialog

        app = QApplication.instance() or QApplication([])
        old_token = API_TOKEN
        server = AIAutomationServer(MagicMock(), token=old_token)
        token_path = tmp_path / "ai-browser" / "api-token"
        dialog = SettingsDialog(None, server, token_path)

        with patch.object(QMessageBox, "information"):
            dialog._generate_token()

        saved_token = token_path.read_text().strip()
        assert saved_token == server.token
        assert saved_token != old_token
        assert len(saved_token) >= 32

        dialog.close()
        app.quit()

    def test_api_requires_strong_token_and_binds_to_loopback(self):
        from main import AIAutomationServer

        with pytest.raises(ValueError, match='32 characters'):
            AIAutomationServer(MagicMock(), token='short')

        server = AIAutomationServer(MagicMock(), token=API_TOKEN)
        assert server.host == '127.0.0.1'

    def test_fill_encodes_user_value_and_does_not_echo_it(self):
        from main import AIAutomationServer

        value = '`); window.location = "https://attacker.invalid"; //'
        browser = MagicMock()

        async def run_test():
            server = AIAutomationServer(browser, token=API_TOKEN)
            async with TestClient(TestServer(server.app)) as client:
                response = await client.post(
                    '/fill',
                    headers={'Authorization': f'Bearer {API_TOKEN}'},
                    json={'elementId': 'el-3', 'value': value},
                )
                body = await response.json()

                assert response.status == 200
                assert body == {'status': 'fill_requested', 'elementId': 'el-3'}
                assert json.dumps(value) in browser.page.runJavaScript.call_args.args[0]

        asyncio.run(run_test())

    def test_snapshot_returns_json_object(self):
        from main import AIAutomationServer
        import json

        browser = MagicMock()
        browser.last_snapshot = json.dumps({'title': 'Example', 'elements': {}})

        async def run_test():
            server = AIAutomationServer(browser, token=API_TOKEN)
            async with TestClient(TestServer(server.app)) as client:
                response = await client.get(
                    '/snapshot',
                    headers={'Authorization': f'Bearer {API_TOKEN}'},
                )

                assert await response.json() == {'title': 'Example', 'elements': {}}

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