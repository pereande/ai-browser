"""Compatibility imports for the packaged accessibility module."""

from ai_browser.accessibility import (
    AccessibilityTree,
    Attribute,
    Bounds,
    Element,
    Role,
    extract_aria_role,
    validate_element_id,
)

__all__ = [
    "AccessibilityTree",
    "Attribute",
    "Bounds",
    "Element",
    "Role",
    "extract_aria_role",
    "validate_element_id",
]
