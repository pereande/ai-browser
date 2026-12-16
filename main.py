#!/usr/bin/env python3
"""
AI-First Browser for Linux - Entry Point
A browser that can be programmatically controlled by AI without visual screenshots.
Uses accessibility API for DOM interaction.
"""

import asyncio
import hmac
import json
import logging
import re
import secrets
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from aiohttp import web
from PyQt6.QtCore import QUrl, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QGridLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QToolBar,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
from token_store import default_token_path, load_or_create_token, save_api_token

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global browser window reference
browser_window = None


class SettingsDialog(QDialog):
    """Manage the authenticated API token."""

    def __init__(self, parent, server, token_path: Path):
        super().__init__(parent)
        self.server = server
        self.token_path = token_path
        self.setWindowTitle("AI-Browser settings")
        self.setModal(True)
        self.resize(480, 180)
        self._setup_ui()

    def _setup_ui(self):
        layout = QGridLayout()
        layout.addWidget(QLabel("Local API token:"), 0, 0, 1, 2)

        self.token_input = QLineEdit(self.server.token)
        self.token_input.setReadOnly(True)
        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.token_input, 1, 0, 1, 2)

        self.visibility_button = QPushButton("Show")
        self.visibility_button.clicked.connect(self._toggle_token_visibility)
        layout.addWidget(self.visibility_button, 2, 0)

        copy_button = QPushButton("Copy")
        copy_button.clicked.connect(self._copy_token)
        layout.addWidget(copy_button, 2, 1)

        generate_button = QPushButton("Generate new token")
        generate_button.clicked.connect(self._generate_token)
        layout.addWidget(generate_button, 3, 0, 1, 2)

        self.setLayout(layout)

    def _toggle_token_visibility(self):
        if self.token_input.echoMode() == QLineEdit.EchoMode.Password:
            self.token_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.visibility_button.setText("Hide")
        else:
            self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.visibility_button.setText("Show")

    def _generate_token(self):
        token = secrets.token_urlsafe(32)
        try:
            save_api_token(token, self.token_path)
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "Token not saved", str(error))
            return

        self.server.update_token(token)
        self.token_input.setText(token)
        QMessageBox.information(
            self,
            "Token rotated",
            "The new token is saved locally. The previous token is now invalid. "
            "Copy it and update any API clients.",
        )

    def _copy_token(self):
        QApplication.clipboard().setText(self.token_input.text())
        QMessageBox.information(self, "Copied", "Token copied to the clipboard.")


class BrowserWindow(QMainWindow):
    """Main browser window with accessibility support"""

    # Signal emitted when page finishes loading
    page_loaded = pyqtSignal(str, dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI-First Browser")
        self.resize(1200, 800)

        self.browser = QWebEngineView()
        self.page = QWebEnginePage()
        self.browser.setPage(self.page)

        # Store DOM snapshot data
        self.last_snapshot = None
        self.element_counter = 0

        # Setup central widget
        central = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.browser)
        central.setLayout(layout)
        self.setCentralWidget(central)

        # Create toolbar
        self._create_toolbar()

        # Connect signals
        self.page.loadFinished.connect(self._on_load_finished)
        self.page.loadStarted.connect(self._on_load_started)
        self.page.loadProgress.connect(self._on_load_progress)

    def _open_settings(self):
        dialog = SettingsDialog(self, self.api_server, self.token_path)
        dialog.exec()

    def _create_toolbar(self):
        """Create navigation toolbar"""
        toolbar = QToolBar()
        self.addToolBar(toolbar)

        # Settings action (cog icon)
        settings_action = QAction("⚙️", self)
        settings_action.setToolTip("Configurações")
        settings_action.triggered.connect(self._open_settings)
        toolbar.addAction(settings_action)

        # Back action
        back_action = QAction("←", self)
        back_action.triggered.connect(self.browser.back)
        toolbar.addAction(back_action)

        # Forward action
        forward_action = QAction("→", self)
        forward_action.triggered.connect(self.browser.forward)
        toolbar.addAction(forward_action)

        # Refresh action
        refresh_action = QAction("⟳", self)
        refresh_action.triggered.connect(self.browser.reload)
        toolbar.addAction(refresh_action)

        # URL bar
        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self._navigate_to_url)
        toolbar.addWidget(self.url_bar)

    def _navigate_to_url(self):
        """Navigate to URL from address bar"""
        url = self.url_bar.text()
        if not url.startswith('http'):
            url = 'https://' + url
        self.navigate_to(url)

    def navigate_to(self, url: str):
        """Navigate to a URL"""
        logger.info(f"Navigating to: {url}")
        self.browser.setUrl(QUrl(url))
        self.url_bar.setText(url)

    def _on_load_started(self):
        """Called when page load starts"""
        logger.debug("Page load started")

    def _on_load_progress(self, progress: int):
        """Called when page load progress changes"""
        if progress == 100:
            logger.debug("Page load finished")

    def _on_load_finished(self, success: bool):
        """Called when page finishes loading"""
        if success:
            # Trigger snapshot after load
            QTimer.singleShot(100, self._take_snapshot)

    def _take_snapshot(self):
        """Extract accessibility tree and store as snapshot"""
        script = '''
        (function() {
            let elementCount = 0;
            const ignoredTags = new Set(['SCRIPT', 'STYLE', 'META']);

            function walk(el) {
                if (ignoredTags.has(el.tagName)) return null;

                const elementId = `el-${++elementCount}`;
                el.setAttribute('data-ai-id', elementId);
                const rect = el.getBoundingClientRect();
                const tagName = el.tagName.toLowerCase();
                const label = el.getAttribute('aria-label') ||
                    el.getAttribute('alt') || el.title || el.innerText || el.textContent || '';
                const attributes = [];

                for (const name of ['href', 'src', 'type', 'placeholder', 'value',
                                    'name', 'id', 'class', 'tabindex']) {
                    const value = el.getAttribute(name);
                    if (value !== null) attributes.push({ name, value });
                }

                return {
                    id: elementId,
                    role: el.getAttribute('role') || el.getAttribute('aria-roledescription') || tagName,
                    name: label.trim().slice(0, 200),
                    tagName,
                    attributes,
                    bounds: {
                        x: rect.x || 0,
                        y: rect.y || 0,
                        width: rect.width || 0,
                        height: rect.height || 0
                    },
                    enabled: !el.disabled,
                    isLink: tagName === 'a',
                    isInput: ['input', 'textarea', 'select'].includes(tagName),
                    isButton: tagName === 'button' || el.getAttribute('role') === 'button',
                    children: Array.from(el.children).map(walk).filter(Boolean)
                };
            }

            try {
                const snapshot = walk(document.documentElement);
                return JSON.stringify({
                    title: document.title,
                    url: window.location.href,
                    html: document.documentElement.outerHTML,
                    elements: snapshot
                });
            } catch (e) {
                return JSON.stringify({ error: e.message, title: document.title, url: window.location.href });
            }
        })();
        '''

        self.page.runJavaScript(script, self._on_snapshot_ready)

    def _on_snapshot_ready(self, result):
        """Handle snapshot result"""
        self.last_snapshot = result
        logger.debug(f"Snapshot captured: {len(str(result))} bytes")


class AIAutomationServer:
    """HTTP/WebSocket server for AI automation commands"""

    def __init__(self, browser: BrowserWindow, token: str, port: int = 8080):
        if not isinstance(token, str) or len(token) < 32:
            raise ValueError("AI_BROWSER_API_TOKEN must contain at least 32 characters.")

        self.browser = browser
        self.host = "127.0.0.1"
        self.port = port
        self.token = token

        @web.middleware
        async def require_token(request, handler):
            supplied = request.headers.get("Authorization", "").encode("utf-8")
            expected = f"Bearer {self.token}".encode("utf-8")
            if not hmac.compare_digest(supplied, expected):
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401,
                    headers={"WWW-Authenticate": "Bearer"},
                )
            return await handler(request)

        self.app = web.Application(middlewares=[require_token])
        self.setup_routes()

    def update_token(self, token: str) -> None:
        if (
            not isinstance(token, str)
            or len(token) < 32
            or token != token.strip()
        ):
            raise ValueError("API token must contain at least 32 characters.")
        self.token = token

    def setup_routes(self):
        """Setup HTTP routes"""
        self.app.router.add_get('/snapshot', self.snapshot)
        self.app.router.add_post('/navigate', self.navigate)
        self.app.router.add_post('/click', self.click)
        self.app.router.add_post('/fill', self.fill)
        self.app.router.add_post('/evaluate', self.evaluate)
        self.app.router.add_get('/', self.index)

    async def index(self, request):
        """Index page with API documentation"""
        return web.Response(text="""
<!DOCTYPE html>
<html>
<head><title>AI Browser API</title></head>
<body>
<h1>AI-First Browser API</h1>
<pre>
GET  /snapshot           - Get accessibility tree
POST /navigate           - Navigate to URL {url: string}
POST /click              - Click element {elementId: string}
POST /fill               - Fill form field {elementId: string, value: string}
POST /evaluate           - Execute JavaScript {script: string}
</pre>
</body>
</html>
""", content_type='text/html')

    async def snapshot(self, request):
        """Get current page snapshot"""
        if self.browser.last_snapshot:
            try:
                snapshot = json.loads(self.browser.last_snapshot)
            except (TypeError, json.JSONDecodeError):
                return web.json_response({'error': 'Invalid snapshot data'}, status=500)
            return web.json_response(snapshot)
        # Trigger snapshot now
        self.browser._take_snapshot()
        await asyncio.sleep(0.5)
        if self.browser.last_snapshot:
            try:
                snapshot = json.loads(self.browser.last_snapshot)
            except (TypeError, json.JSONDecodeError):
                return web.json_response({'error': 'Invalid snapshot data'}, status=500)
            return web.json_response(snapshot)
        return web.json_response({'error': 'No snapshot available'}, status=500)

    async def navigate(self, request):
        """Navigate to URL"""
        try:
            data = await request.json()
            url = data.get('url')
            parsed_url = urlsplit(url) if isinstance(url, str) else None
            if not parsed_url or parsed_url.scheme not in {'http', 'https'} or not parsed_url.netloc:
                return web.json_response({'error': 'A valid HTTP(S) URL is required'}, status=400)
            self.browser.navigate_to(url)
            return web.json_response({'status': 'navigating', 'url': url})
        except Exception as e:
            return web.json_response({'error': str(e)}, status=500)

    async def click(self, request):
        """Click element by ID"""
        try:
            data = await request.json()
            element_id = data.get('elementId')
            if not isinstance(element_id, str) or not re.fullmatch(r'el-[1-9]\d*', element_id):
                return web.json_response({'error': 'Invalid elementId'}, status=400)

            element_id_js = json.dumps(element_id)
            script = f'''
            (function() {{
                const element = Array.from(document.querySelectorAll('[data-ai-id]'))
                    .find((candidate) => candidate.getAttribute('data-ai-id') === {element_id_js});
                if (element) {{
                    element.click();
                    return {{ success: true }};
                }}
                return {{ success: false, error: "Element not found" }};
            }})();
            '''

            self.browser.page.runJavaScript(script, lambda result: None)
            return web.json_response({'status': 'click_requested', 'elementId': element_id})
        except Exception as e:
            return web.json_response({'error': str(e)}, status=500)

    async def fill(self, request):
        """Fill form field"""
        try:
            data = await request.json()
            element_id = data.get('elementId')
            value = data.get('value', '')
            if not isinstance(element_id, str) or not re.fullmatch(r'el-[1-9]\d*', element_id):
                return web.json_response({'error': 'Invalid elementId'}, status=400)
            if not isinstance(value, str):
                return web.json_response({'error': 'value must be a string'}, status=400)

            element_id_js = json.dumps(element_id)
            value_js = json.dumps(value)
            script = f'''
            (function() {{
                const element = Array.from(document.querySelectorAll('[data-ai-id]'))
                    .find((candidate) => candidate.getAttribute('data-ai-id') === {element_id_js});
                if (element && (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA')) {{
                    element.value = {value_js};
                    element.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    element.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    return {{ success: true }};
                }}
                return {{ success: false, error: 'Input element not found' }};
            }})();
            '''

            self.browser.page.runJavaScript(script, lambda result: None)
            return web.json_response({'status': 'fill_requested', 'elementId': element_id})
        except Exception as e:
            return web.json_response({'error': str(e)}, status=500)

    async def evaluate(self, request):
        """Execute JavaScript in page context"""
        try:
            data = await request.json()
            script = data.get('script')
            if not isinstance(script, str) or not script.strip():
                return web.json_response({'error': 'script must be a non-empty string'}, status=400)

            # Queue the script execution
            future = asyncio.get_running_loop().create_future()

            def finish_evaluation(result):
                if not future.done():
                    future.set_result(result)

            self.browser.page.runJavaScript(script, finish_evaluation)

            # Wait for result
            result = await asyncio.wait_for(future, timeout=5.0)
            return web.json_response({'result': result})
        except asyncio.TimeoutError:
            return web.json_response({'error': 'Script execution timeout'}, status=500)
        except Exception as e:
            return web.json_response({'error': str(e)}, status=500)

    async def run(self):
        """Run the server"""
        runner = web.AppRunner(self.app)
        await runner.setup()
        try:
            site = web.TCPSite(runner, self.host, self.port)
            await site.start()
        except Exception:
            await runner.cleanup()
            raise
        logger.info(f"AI Automation API running on http://{self.host}:{self.port}")
        return runner


def run_browser():
    """Run the browser application"""
    global browser_window

    token_path = default_token_path()
    token = load_or_create_token(token_path)

    app = QApplication(sys.argv)

    browser_window = BrowserWindow()
    server = AIAutomationServer(browser_window, token=token)
    browser_window.api_server = server
    browser_window.token_path = token_path
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    runner = None
    timer = QTimer()

    def process_asyncio_events():
        loop.call_soon(loop.stop)
        loop.run_forever()

    timer.timeout.connect(process_asyncio_events)
    timer.start(10)

    try:
        runner = loop.run_until_complete(server.run())
        browser_window.show()
        return app.exec()
    finally:
        timer.stop()
        if runner is not None:
            loop.run_until_complete(runner.cleanup())
        loop.close()


if __name__ == '__main__':
    run_browser()