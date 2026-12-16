#!/usr/bin/env python3
"""
Python Execution Bridge for AI-First Browser
Provides Python execution within the browser context via Pyodide.
"""

import asyncio
import json
import logging
import tempfile
import os
import re
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class PythonResult:
    """Result from Python code execution"""
    success: bool
    result: Any = None
    error: str = ""
    execution_time_ms: float = 0.0


class PythonExecutor:
    """Executes trusted Python code with the current user's OS permissions."""

    def __init__(self, use_pyodide: bool = True):
        self.use_pyodide = use_pyodide
        self._pyodide_available = False

    async def execute(self, code: str, timeout: float = 10.0) -> PythonResult:
        """Execute Python code and return result"""
        start = time.perf_counter()

        if self.use_pyodide and self._pyodide_available:
            result = await self._execute_pyodide(code, timeout)
        else:
            result = await self._execute_subprocess(code, timeout)
        result.execution_time_ms = (time.perf_counter() - start) * 1000
        return result

    async def _execute_pyodide(self, code: str, timeout: float) -> PythonResult:
        """Execute via Pyodide (in-browser Python)"""
        # This would be called from within the browser context using Pyodide
        # For now, fall back to subprocess
        return await self._execute_subprocess(code, timeout)

    async def _execute_subprocess(self, code: str, timeout: float) -> PythonResult:
        """Execute Python in a subprocess"""
        try:
            # Create temp file with code
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_path = f.name

            try:
                proc = await asyncio.create_subprocess_exec(
                    'python3', temp_path,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )

                try:
                    stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout)
                except asyncio.TimeoutError:
                    if proc.returncode is None:
                        try:
                            proc.kill()
                        except ProcessLookupError:
                            pass
                    await proc.communicate()
                    raise

                return PythonResult(
                    success=proc.returncode == 0,
                    result=stdout.decode() if stdout else None,
                    error=stderr.decode() if stderr else "",
                )

            finally:
                try:
                    os.unlink(temp_path)
                except FileNotFoundError:
                    pass

        except asyncio.TimeoutError:
            return PythonResult(
                success=False,
                error=f"Execution timed out after {timeout}s"
            )
        except Exception as e:
            return PythonResult(
                success=False,
                error=str(e)
            )


class BrowserPythonBridge:
    """Bridge between browser DOM and Python execution"""

    def __init__(self, executor: Optional[PythonExecutor] = None):
        self.executor = executor or PythonExecutor()
        self.session_id = None

    async def execute_with_selenium_api(self, code: str) -> PythonResult:
        """Execute Python code that can interact with browser DOM"""
        # This would execute code like:
        # page.click('#element-id')
        # element = page.find(By.ID, 'my-element')
        # print(element.text)

        # For demonstration, we'll execute in a subprocess
        return await self.executor.execute(code)

    def get_pyodide_js(self) -> str:
        """Get Pyodide initialization JavaScript"""
        return """
        <script>
        async function initPyodide() {
            const pyodide = await loadPyodide({
                indexURL: "https://cdn.jsdelivr.net/pyodide/v0.24.1/full/"
            });

            // Expose to window
            window.pyodide = pyodide;

            // Make it available for async calls
            return pyodide;
        }

        initPyodide().then(() => {
            console.log("Pyodide initialized");
        });
        </script>
        """


class PythonAPI:
    """REST API endpoints for Python execution"""

    def __init__(self, bridge: BrowserPythonBridge):
        self.bridge = bridge

    async def execute(self, request_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Python code via API"""
        code = request_dict.get('code', '')
        timeout = request_dict.get('timeout', 10.0)

        if not code:
            return {'success': False, 'error': 'No code provided'}

        result = await self.bridge.executor.execute(code, timeout)

        return {
            'success': result.success,
            'result': result.result,
            'error': result.error,
            'execution_time_ms': result.execution_time_ms
        }

    async def install_package(self, package: str, timeout: float = 60.0) -> Dict[str, Any]:
        """Install a Python package via pip"""
        if not isinstance(package, str) or len(package) > 214 or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9._-]*", package
        ):
            return {'success': False, 'error': 'Invalid package name'}

        try:
            package_literal = json.dumps(package)
            result = await self.bridge.executor.execute(
                f"import subprocess; subprocess.run(['pip', 'install', {package_literal}], check=True)",
                timeout=timeout
            )
            return {
                'success': result.success,
                'output': result.result,
                'error': result.error
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    async def list_packages(self) -> Dict[str, Any]:
        """List installed Python packages"""
        code = "import pkg_resources; print([f'{p.key}=={p.version}' for p in pkg_resources.working_set])"
        result = await self.bridge.executor.execute(code)
        return {
            'success': result.success,
            'packages': result.result.split('\n') if result.result else []
        }