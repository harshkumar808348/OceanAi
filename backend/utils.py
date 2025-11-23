"""Compatibility shim: re-export key functions and config from modular backend components.

This module preserves the old `backend.utils` API while the implementation
is split across smaller files for readability.
"""

from .html_parser import parse_html_file, build_css_selector_from_element, choose_best_selector
from .config import (
    BASE_DIR, DATA_DIR, DOCS_DIR, HTML_DIR, SCRIPTS_DIR,
    KB_PATH, SENTENCE_INDEX_PATH, TESTCASES_PATH
)

__all__ = [
    'parse_html_file', 'build_css_selector_from_element', 'choose_best_selector',
    'build_kb_from_docs', 'query_kb', 'reset_data',
    'generate_testcases_from_html', 'extract_expectations_from_hits',
    'generate_selenium_script',
    'BASE_DIR', 'DATA_DIR', 'DOCS_DIR', 'HTML_DIR', 'SCRIPTS_DIR',
    'KB_PATH', 'SENTENCE_INDEX_PATH', 'TESTCASES_PATH',
]


def build_kb_from_docs(*args, **kwargs):
    from .kb import build_kb_from_docs as _fn
    return _fn(*args, **kwargs)


def query_kb(*args, **kwargs):
    from .kb import query_kb as _fn
    return _fn(*args, **kwargs)


def reset_data(*args, **kwargs):
    from .kb import reset_data as _fn
    return _fn(*args, **kwargs)


def generate_testcases_from_html(*args, **kwargs):
    from .testcase_generator import generate_testcases_from_html as _fn
    return _fn(*args, **kwargs)


def extract_expectations_from_hits(*args, **kwargs):
    from .testcase_generator import extract_expectations_from_hits as _fn
    return _fn(*args, **kwargs)


def generate_selenium_script(*args, **kwargs):
    from .script_generator import generate_selenium_script as _fn
    return _fn(*args, **kwargs)
