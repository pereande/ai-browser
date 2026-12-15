#!/usr/bin/env python3
"""Tests for Python bridge module"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from python_bridge import PythonExecutor, PythonResult, BrowserPythonBridge, PythonAPI


class TestPythonExecutor:
    """Tests for PythonExecutor class"""

    def test_execute_simple(self):
        """Test simple Python execution"""
        executor = PythonExecutor(use_pyodide=False)

        async def run_test():
            result = await executor.execute("print('hello')")
            assert result.success is True

        asyncio.run(run_test())

    def test_execute_math(self):
        """Test Python math execution"""
        executor = PythonExecutor(use_pyodide=False)

        async def run_test():
            result = await executor.execute("1 + 2 + 3")
            assert result.success is True

        asyncio.run(run_test())

    def test_execute_timeout(self):
        """Test execution timeout"""
        executor = PythonExecutor(use_pyodide=False)

        async def run_test():
            result = await executor.execute("import time; time.sleep(5)", timeout=0.1)
            assert result.success is False

        asyncio.run(run_test())


class TestPythonBridge:
    """Tests for BrowserPythonBridge class"""

    def test_bridge_initialization(self):
        """Test bridge initialization"""
        bridge = BrowserPythonBridge()
        assert bridge.executor is not None

    def test_execute_with_selenium_api(self):
        """Test Python execution through bridge"""
        bridge = BrowserPythonBridge()

        async def run_test():
            result = await bridge.execute_with_selenium_api("'hello world'")
            assert result.success is True

        asyncio.run(run_test())


class TestPythonAPI:
    """Tests for Python API endpoints"""

    def test_execute_endpoint(self):
        """Test execute endpoint"""
        executor = PythonExecutor(use_pyodide=False)
        api = PythonAPI(BrowserPythonBridge(executor))

        async def run_test():
            result = await api.execute({'code': '42', 'timeout': 5.0})
            assert 'success' in result

        asyncio.run(run_test())

    def test_execute_missing_code(self):
        """Test execute with missing code"""
        api = PythonAPI(BrowserPythonBridge())

        async def run_test():
            result = await api.execute({})
            assert result['success'] is False

        asyncio.run(run_test())

    def test_install_package_rejects_code_as_package_name(self):
        executor = MagicMock()
        executor.execute = AsyncMock()
        api = PythonAPI(BrowserPythonBridge(executor))

        async def run_test():
            result = await api.install_package("demo'; __import__('os').system('id')")

            assert result['success'] is False
            executor.execute.assert_not_awaited()

        asyncio.run(run_test())