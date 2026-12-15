#!/usr/bin/env python3
"""Tests for accessibility module"""

import pytest
import json
from ai_browser.accessibility import (
    AccessibilityTree, Element, Bounds, Role,
    extract_aria_role, validate_element_id
)


class TestAccessibilityTree:
    """Tests for AccessibilityTree class"""

    def test_from_json_simple(self):
        """Test parsing simple JSON snapshot"""
        data = {
            'title': 'Test Page',
            'url': 'https://example.com',
            'elements': {
                'id': 'el-1',
                'role': 'link',
                'name': 'Example Domain',
                'tagName': 'a',
                'attributes': [{'name': 'href', 'value': 'https://example.com'}],
                'bounds': {'x': 0, 'y': 0, 'width': 100, 'height': 20},
                'enabled': True,
                'children': []
            }
        }

        tree = AccessibilityTree.from_json(data)
        assert tree._title == 'Test Page'
        assert tree._url == 'https://example.com'
        assert tree.root is not None

    def test_find_by_id(self):
        """Test finding element by ID"""
        data = {
            'title': 'Test',
            'url': 'https://test.com',
            'elements': {
                'id': 'el-1',
                'role': 'link',
                'name': 'Link 1',
                'tagName': 'a',
                'children': []
            }
        }

        tree = AccessibilityTree.from_json(data)
        elem = tree.find_by_id('el-1')
        assert elem is not None
        assert elem.name == 'Link 1'

    def test_find_by_role(self):
        """Test finding elements by role"""
        data = {
            'title': 'Test',
            'url': 'https://test.com',
            'elements': {
                'id': 'el-1',
                'role': 'link',
                'name': 'Link 1',
                'tagName': 'a',
                'children': []
            }
        }

        tree = AccessibilityTree.from_json(data)
        links = tree.find_links(limit=10)
        assert len(links) == 1
        assert links[0].role == 'link'


class TestElement:
    """Tests for Element class"""

    def test_to_dict(self):
        """Test Element serialization"""
        elem = Element(
            id='el-1',
            role='link',
            name='Test Link',
            tag_name='a',
            bounds=Bounds(x=10, y=20, width=100, height=30)
        )

        result = elem.to_dict()
        assert result['id'] == 'el-1'
        assert result['role'] == 'link'
        assert result['bounds']['x'] == 10
        assert 'children' not in result  # Empty children not included

    def test_element_repr(self):
        """Test Element string representation"""
        elem = Element(id='el-123', role='button', name='Click Me')
        assert 'el-123' in repr(elem)
        assert 'button' in repr(elem)


class TestUtilities:
    """Tests for utility functions"""

    def test_validate_element_id(self):
        """Test element ID validation"""
        assert validate_element_id('el-1') is True
        assert validate_element_id('el-100') is True
        assert validate_element_id('invalid') is False
        assert validate_element_id('') is False
        assert validate_element_id('button-1') is False

    def test_extract_aria_role(self):
        """Test ARIA role extraction"""
        role = extract_aria_role('a', {'href': '#'})
        assert role == 'link'

        role = extract_aria_role('button', {})
        assert role == 'button'

        role = extract_aria_role('div', {'role': 'custom-button'})
        assert role == 'custom-button'

        role = extract_aria_role('span', {})
        assert role == 'generic'