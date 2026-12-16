#!/usr/bin/env python3
"""
AI-First Browser for Linux - Entry Point
A browser that can be programmatically controlled by AI without visual screenshots.
Uses accessibility API for DOM interaction.
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any

from aiohttp import web
from PyQt6.QtCore import QUrl, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                              QToolBar, QLineEdit, QDialog, QGridLayout,
                              QLabel, QPushButton, QLineEdit as QLE, QHBoxLayout,
                              QMessageBox)
from PyQt6.QtWebEngineWidgets import QWebEngineView, QWebEnginePage
from PyQt6.QtGui import QClipboard, QAction, QIcon
import secrets

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global browser window reference
browser_window = None


class SettingsDialog(QDialog):
    """Configuration dialog for API token"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Configurações do AI-Browser")
        self.setModal(True)
        self.resize(450, 200)
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        """Setup UI elements"""
        layout = QGridLayout()

        # Token label
        layout.addWidget(QLabel("Token da API:", 0, 0, 1, 2))

        # Token display
        self.token_label = QLineEdit()
        self.token_label.setReadOnly(True)
        self.token_label.setPlaceholderText("Sem token definido")
        layout.addWidget(self.token_label, 1, 0, 1, 2)

        # Generate button
        self.gen_btn = QPushButton("🎲 Gerar Novo Token")
        self.gen_btn.clicked.connect(self._generate_token)
        layout.addWidget(self.gen_btn, 2, 0)

        # Copy button
        self.copy_btn = QPushButton("📋 Copiar")
        self.copy_btn.clicked.connect(self._copy_token)
        layout.addWidget(self.copy_btn, 2, 1)

        # Close button
        close_btn = QPushButton("✓ Fechar")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, 3, 0, 1, 2)

        self.setLayout(layout)

    def _load_settings(self):
        """Load settings from environment or config file"""
        import os
        token = os.environ.get('AI_BROWSER_API_TOKEN', '')
        if token:
            self.token_label.setText(token)

    def _generate_token(self):
        """Generate a new random token"""
        token = secrets.token_urlsafe(32)
        self.token_label.setText(token)

        # Show info about using it
        QMessageBox.information(self, "Token Gerado",
            "Novo token gerado!\n\n"
            "Para usá-lo, inicie o browser com:\n"
            "  export AI_BROWSER_API_TOKEN=\"" + token + "\"\n"
            "  ./start.sh")

    def _copy_token(self):
        """Copy token to clipboard"""
        token = self.token_label.text()
        if token:
            clipboard = QApplication.clipboard()
            clipboard.setText(token)
            QMessageBox.information(self, "Copiado", "Token copiado para a área de transferência!")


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
        """Open settings dialog"""
        dialog = SettingsDialog(self)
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
        html = self.page.runJavaScript('document.documentElement.outerHTML')

        # Create accessibility tree via JavaScript
        script = '''
        (function() {
            const tree = {
                id: 'root',
                role: 'document',
                name: document.title,
                tagName: 'html',
                children: [],
                attributes: {},
                bounds: { x: 0, y: 0, width: 0, height: 0 }
            };

            function walk(node, parent, counter) {
                const walker = document.createTreeWalker(
                    node,
                    NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
                    null,
                    false
                );

                const visited = new Set();
                let elementCount = counter;

                while (walker.nextNode()) {
                    const el = walker.currentNode;

                    // Skip if we've visited this node
                    if (visited.has(el)) continue;
                    visited.add(el);

                    // Skip script and style elements
                    if (el.tagName && (el.tagName.toLowerCase() === 'script' ||
                                      el.tagName.toLowerCase() === 'style' ||
                                      el.tagName.toLowerCase() === 'meta')) {
                        continue;
                    }

                    const rect = el.getBoundingClientRect ? el.getBoundingClientRect() : {};
                    const ariaRole = el.getAttribute('role') || el.getAttribute('aria-roledescription') ||
                                     el.tagName.toLowerCase();
                    const ariaLabel = el.getAttribute('aria-label') ||
                                      el.getAttribute('alt') ||
                                      el.textContent ||
                                      el.title || '';

                    const elementId = `el-${++elementCount}`;

                    const elementData = {
                        id: elementId,
                        role: ariaRole,
                        name: ariaLabel.trim().substring(0, 200),
                        tagName: el.tagName ? el.tagName.toLowerCase() : '',
                        attributes: [],
                        bounds: {
                            x: rect.x || 0,
                            y: rect.y || 0,
                            width: rect.width || 0,
                            height: rect.height || 0
                        },
                        enabled: !el.disabled,
                        isLink: el.tagName && el.tagName.toLowerCase() === 'a',
                        isInput: el.tagName && ['INPUT', 'TEXTAREA', 'SELECT'].includes(el.tagName),
                        isButton: el.tagName && ['BUTTON'].includes(el.tagName) ||
                                  (el.getAttribute('role') === 'button')
                    };

                    // Collect important attributes
                    const importantAttrs = ['href', 'src', 'type', 'placeholder',
                                           'value', 'name', 'id', 'class', 'tabindex'];
                    for (const attr of importantAttrs) {
                        const val = el.getAttribute(attr);
                        if (val) elementData.attributes.push({ name: attr, value: val });
                    }

                    // Get children
                    const children = [];
                    for (const child of el.children) {
                        const childData = walk(child, elementData, elementCount);
                        if (childData) {
                            children.push(childData);
                            elementCount = childData._count;
                            delete childData._count;
                        }
                    }

                    elementData.children = children;
                    elementData._count = elementCount;

                    return elementData;
                }

                return null;
            }

            try {
                const snapshot = walk(document.documentElement, tree, 0);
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

    def __init__(self, browser: BrowserWindow, port: int = 8080):
        self.browser = browser
        self.port = port
        self.app = web.Application()
        self.setup_routes()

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
            return web.json_response(self.browser.last_snapshot)
        # Trigger snapshot now
        self.browser._take_snapshot()
        await asyncio.sleep(0.5)
        if self.browser.last_snapshot:
            return web.json_response(self.browser.last_snapshot)
        return web.json_response({'error': 'No snapshot available'}, status=500)

    async def navigate(self, request):
        """Navigate to URL"""
        try:
            data = await request.json()
            url = data.get('url')
            if not url:
                return web.json_response({'error': 'URL required'}, status=400)
            self.browser.navigate_to(url)
            return web.json_response({'status': 'navigating', 'url': url})
        except Exception as e:
            return web.json_response({'error': str(e)}, status=500)

    async def click(self, request):
        """Click element by ID"""
        try:
            data = await request.json()
            element_id = data.get('elementId')
            if not element_id:
                return web.json_response({'error': 'elementId required'}, status=400)

            # Find element and click
            script = f'''
            (function() {{
                const element = document.querySelector('[data-ai-id="{element_id}'], #{element_id}');
                if (element) {{
                    element.click();
                    return {{ success: true }};
                }}
                // Try to find by ID pattern
                const allElements = document.querySelectorAll('[id], a, button, input');
                for (const el of allElements) {{
                    if (el.id === "{element_id}" || el.id && el.id.includes("{element_id}")) {{
                        el.click();
                        return {{ success: true, method: "id-fallback" }};
                    }}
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

            # Escape value for JavaScript using json.dumps
            escaped_value = json.dumps(value)[1:-1]  # Remove surrounding quotes

            script = f"""
            (function() {{
                const element = document.querySelector('[{element_id}'], #{element_id}');
                if (element && (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA')) {{
                    element.value = "{escaped_value}";
                    element.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    element.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    return {{ success: true }};
                }}
                return {{ success: false, error: 'Input element not found' }};
            }})();
            """

            self.browser.page.runJavaScript(script, lambda result: None)
            return web.json_response({'status': 'fill_requested', 'elementId': element_id, 'value': value})
        except Exception as e:
            return web.json_response({'error': str(e)}, status=500)

    async def evaluate(self, request):
        """Execute JavaScript in page context"""
        try:
            data = await request.json()
            script = data.get('script')
            if not script:
                return web.json_response({'error': 'script required'}, status=400)

            # Queue the script execution
            future = asyncio.Future()
            self.browser.page.runJavaScript(script, lambda result: future.set_result(result))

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
        site = web.TCPSite(runner, '0.0.0.0', self.port)
        await site.start()
        logger.info(f"AI Automation API running on http://0.0.0.0:{self.port}")


def run_browser():
    """Run the browser application"""
    global browser_window

    app = QApplication(sys.argv)

    browser_window = BrowserWindow()
    browser_window.show()

    # Create server
    server = AIAutomationServer(browser_window)

    # Start asyncio event loop in a timer
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def run_server():
        await server.run()

    # Run asyncio server
    QTimer.singleShot(0, lambda: asyncio.create_task(run_server()))

    sys.exit(app.exec())


if __name__ == '__main__':
    run_browser()