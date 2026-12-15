#!/usr/bin/env python3
"""
Accessibility Tree Extraction for AI-First Browser
Provides structured DOM access without visual screenshots.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum
import json
import logging

logger = logging.getLogger(__name__)


class Role(Enum):
    """ARIA roles for semantic element categorization"""
    DOCUMENT = "document"
    LINK = "link"
    BUTTON = "button"
    INPUT = "input"
    TEXT = "text"
    HEADING = "heading"
    LIST = "list"
    LISTITEM = "listitem"
    TREE = "tree"
    TREEITEM = "treeitem"
    GRID = "grid"
    GRIDCELL = "gridcell"
    ALERT = "alert"
    STATUS = "status"
    PROGRESSBAR = "progressbar"
    TAB = "tab"
    TABPANEL = "tabpanel"
    MENU = "menu"
    MENUITEM = "menuitem"
    FORM = "form"


@dataclass
class Bounds:
    """Bounding box coordinates for an element"""
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0


@dataclass
class Attribute:
    """HTML attribute"""
    name: str
    value: str


@dataclass
class Element:
    """Represents an accessible element in the DOM tree"""
    id: str
    role: str
    name: str = ""
    tag_name: str = ""
    attributes: List[Dict[str, str]] = field(default_factory=list)
    bounds: Bounds = field(default_factory=Bounds)
    enabled: bool = True
    is_link: bool = False
    is_input: bool = False
    is_button: bool = False
    children: List['Element'] = field(default_factory=list)
    text_content: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {
            'id': self.id,
            'role': self.role,
            'name': self.name,
            'tagName': self.tag_name,
            'attributes': self.attributes,
            'bounds': asdict(self.bounds),
            'enabled': self.enabled,
            'isLink': self.is_link,
            'isInput': self.is_input,
            'isButton': self.is_button,
        }
        if self.children:
            result['children'] = [c.to_dict() for c in self.children]
        return result

    def __repr__(self) -> str:
        return f"Element(id={self.id!r}, role={self.role!r}, name={self.name!r})"


class AccessibilityTree:
    """Manages the accessibility tree for a page"""

    def __init__(self, root: Optional[Element] = None):
        self.root: Optional[Element] = root
        self.elements: Dict[str, Element] = {}  # Flattened element lookup by ID
        self._url: str = ""
        self._title: str = ""
        self._html: str = ""

    @classmethod
    def from_json(cls, data: Dict[str, Any]) -> 'AccessibilityTree':
        """Create tree from snapshot JSON (browser-generated)"""
        tree = cls()
        tree._url = data.get('url', '')
        tree._title = data.get('title', '')
        tree._html = data.get('html', '')

        if 'elements' in data:
            raw_elements = data['elements']
            tree.root, _ = cls._parse_element(raw_elements, 0)
            tree._build_lookup(tree.root, tree.elements)

        return tree

    @classmethod
    def _parse_element(cls, data: Dict[str, Any], counter: int) -> tuple:
        """Recursively parse element data into Element object"""
        counter += 1
        elem_id = data.get('id', f'el-{counter}')

        bounds_data = data.get('bounds', {})
        bounds = Bounds(
            x=bounds_data.get('x', 0),
            y=bounds_data.get('y', 0),
            width=bounds_data.get('width', 0),
            height=bounds_data.get('height', 0)
        )

        element = Element(
            id=elem_id,
            role=data.get('role', 'generic'),
            name=data.get('name', ''),
            tag_name=data.get('tagName', ''),
            attributes=data.get('attributes', []),
            bounds=bounds,
            enabled=data.get('enabled', True),
            is_link=data.get('isLink', False),
            is_input=data.get('isInput', False),
            is_button=data.get('isButton', False),
        )

        # Parse children
        children = []
        for child_data in data.get('children', []):
            child, new_counter = cls._parse_element(child_data, counter)
            children.append(child)
            counter = new_counter

        element.children = children
        return element, counter

    def _build_lookup(self, element: Element, lookup: Dict[str, Element]):
        """Build flattened lookup dictionary for quick element access"""
        lookup[element.id] = element
        for child in element.children:
            self._build_lookup(child, lookup)

    def find_by_id(self, element_id: str) -> Optional[Element]:
        """Find element by its unique ID"""
        return self.elements.get(element_id)

    def find_by_role(self, role: str, limit: int = 100) -> List[Element]:
        """Find all elements with a specific role"""
        results = []
        for elem in self.elements.values():
            if elem.role == role:
                results.append(elem)
                if len(results) >= limit:
                    break
        return results

    def find_by_name(self, name: str, exact: bool = False) -> List[Element]:
        """Find elements by accessible name"""
        results = []
        search_name = name.lower()
        for elem in self.elements.values():
            elem_name = elem.name.lower()
            if exact:
                if elem_name == search_name:
                    results.append(elem)
            else:
                if search_name in elem_name:
                    results.append(elem)
        return results

    def find_links(self, limit: int = 100) -> List[Element]:
        """Find all clickable links"""
        return self.find_by_role('link')[:limit]

    def find_buttons(self, limit: int = 100) -> List[Element]:
        """Find all buttons"""
        return self.find_by_role('button')[:limit]

    def find_inputs(self, limit: int = 100) -> List[Element]:
        """Find all input fields"""
        results = []
        for elem in self.elements.values():
            if elem.is_input:
                results.append(elem)
                if len(results) >= limit:
                    break
        return results

    def to_json(self) -> str:
        """Export tree as JSON string"""
        data = {
            'title': self._title,
            'url': self._url,
            'html_length': len(self._html),
            'element_count': len(self.elements),
            'root': self.root.to_dict() if self.root else None,
        }
        return json.dumps(data, indent=2)

    def get_summary(self) -> Dict[str, Any]:
        """Get a quick summary of the page"""
        links = self.find_links()
        buttons = self.find_buttons()
        inputs = self.find_inputs()

        return {
            'title': self._title,
            'url': self._url,
            'element_count': len(self.elements),
            'links_count': len(links),
            'buttons_count': len(buttons),
            'inputs_count': len(inputs),
            'has_html': len(self._html) > 0,
        }


def extract_aria_role(tag_name: str, attributes: Dict[str, str]) -> str:
    """Determine ARIA role from tag name and attributes"""
    # Explicit role attribute takes precedence
    if 'role' in attributes:
        return attributes['role']

    # Infer from tag name
    tag_lower = tag_name.lower()
    role_map = {
        'a': 'link',
        'button': 'button',
        'input': 'input',
        'textarea': 'textbox',
        'select': 'combobox',
        'img': 'img',
        'table': 'grid',
        'ul': 'list',
        'ol': 'list',
        'li': 'listitem',
        'nav': 'navigation',
        'header': 'banner',
        'footer': 'contentinfo',
        'main': 'main',
        'aside': 'complementary',
        'form': 'form',
        'h1': 'heading',
        'h2': 'heading',
        'h3': 'heading',
        'h4': 'heading',
        'h5': 'heading',
        'h6': 'heading',
    }

    return role_map.get(tag_lower, 'generic')


def validate_element_id(element_id: str) -> bool:
    """Validate that an element ID is properly formatted"""
    if not element_id:
        return False
    if not element_id.startswith('el-'):
        return False
    try:
        num = int(element_id[3:])
        return num > 0
    except ValueError:
        return False