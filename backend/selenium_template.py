"""Helper to render a clean, modular Selenium Python script for a testcase.

This module produces a self-contained Python script string that:
- Uses webdriver-manager and WebDriverWait for robustness
- Includes helper functions (`get_driver`, `wait_for_element`) inside the generated script
- Emits grounding comments and defensive assertions
"""
from typing import Dict, Any, List, Optional
import json
import html
from pathlib import Path


def _escape_triple(text: str) -> str:
    # avoid closing triple quotes accidentally
    return text.replace('"""', '\"\"\"')


def render_script(testcase: Dict[str, Any], base_url: Optional[str] = None) -> str:
    tc_id = testcase.get('id')
    grounding = testcase.get('grounding', [])[:3]
    steps = testcase.get('steps', [])
    source_file = testcase.get('source_file')

    parts: List[str] = []
    parts.append('from selenium import webdriver')
    parts.append('from selenium.webdriver.common.by import By')
    parts.append('from selenium.webdriver.chrome.service import Service')
    parts.append('from selenium.webdriver.support.ui import WebDriverWait')
    parts.append('from selenium.webdriver.support import expected_conditions as EC')
    parts.append('from webdriver_manager.chrome import ChromeDriverManager')
    parts.append('from pathlib import Path')
    parts.append('import time')
    parts.append('')

    parts.append('def get_driver(headless: bool = False):')
    parts.append('    from selenium.webdriver.chrome.options import Options')
    parts.append('    opts = Options()')
    parts.append('    if headless:')
    parts.append('        opts.add_argument("--headless=new")')
    parts.append('        opts.add_argument("--disable-gpu")')
    parts.append('    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)')
    parts.append('')

    parts.append('def wait_for_element(driver, by, selector, timeout=10):')
    parts.append('    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, selector)))')
    parts.append('')

    parts.append('def run_test(base_url=None, headless=False):')
    parts.append('    driver = get_driver(headless=headless)')
    parts.append('    try:')
    if base_url:
        parts.append(f'        url = r"{base_url}"')
    else:
        if source_file:
            parts.append(f'        url = Path(r"{html.escape(str(Path("data/html") / source_file))}").resolve().as_uri()')
        else:
            parts.append('        url = None')
    parts.append('        if url:')
    parts.append('            driver.get(url)')
    parts.append('        time.sleep(0.5)')
    parts.append('')
    parts.append('        # Grounding excerpts (top 3):')
    for g in grounding:
        sentence = (g.get('sentence') or '').replace('\n', ' ')
        src = (g.get('source') or {}).get('file', '')
        parts.append(f'        # - {sentence} ({src})')
    parts.append('')

    for step in steps:
        action = step.get('action')
        selector = step.get('selector')
        if not selector and action != 'assert_url_contains':
            parts.append(f'        # Skipping step without selector: {action}')
            continue

        # choose locator
        if selector and selector.startswith('#'):
            by = 'By.ID'
            sel = selector[1:]
        elif selector and selector.startswith('[name="'):
            by = 'By.NAME'
            sel = selector.split('="', 1)[1].rstrip(']"')
        elif selector and 'data-testid' in selector:
            by = 'By.CSS_SELECTOR'
            sel = selector
        else:
            by = 'By.CSS_SELECTOR'
            sel = selector

        if action == 'assert_present':
            parts.append(f'        try:')
            parts.append(f'            wait_for_element(driver, {by}, r"{sel}", timeout=8)')
            parts.append('        except Exception as e:')
            parts.append(f'            raise AssertionError(f"Element not present: {sel} - {{e}}")')
        elif action == 'click':
            parts.append(f'        try:')
            parts.append(f'            el = wait_for_element(driver, {by}, r"{sel}", timeout=8)')
            parts.append('            el.click()')
            parts.append('            time.sleep(0.3)')
            parts.append('        except Exception as e:')
            parts.append(f'            raise AssertionError(f"Click failed for selector: {sel} - {{e}}")')
        elif action in ('type', 'fill'):
            val = step.get('value', '')
            parts.append(f'        el = wait_for_element(driver, {by}, r"{sel}", timeout=8)')
            parts.append('        el.clear()')
            parts.append(f'        el.send_keys(r"{val}")')
        elif action == 'submit':
            parts.append(f'        try:')
            parts.append(f'            el = wait_for_element(driver, {by}, r"{sel}", timeout=8)')
            parts.append('            el.submit()')
            parts.append('        except Exception:')
            parts.append('            pass')
        elif action == 'assert_text':
            val = step.get('value', '')
            parts.append(f'        el = wait_for_element(driver, {by}, r"{sel}", timeout=8)')
            parts.append('        txt = (el.text or el.get_attribute("value") or "")')
            parts.append(f'        if r"{val}" not in txt:')
            parts.append(f'            raise AssertionError("Expected text not found in element: {val}")')
        elif action == 'assert_disabled':
            parts.append(f'        el = wait_for_element(driver, {by}, r"{sel}", timeout=8)')
            parts.append('        disabled = el.get_attribute("disabled") or not el.is_enabled()')
            parts.append('        if not disabled:')
            parts.append('            raise AssertionError("Expected element to be disabled")')
        elif action == 'assert_url_contains':
            val = step.get('value', '')
            if val:
                parts.append(f'        if r"{val}" not in driver.current_url:')
                parts.append(f'            raise AssertionError("Expected URL to contain: {val}")')
        else:
            parts.append(f'        # Unsupported action in runner: {action}')

    parts.append('    finally:')
    parts.append('        time.sleep(0.2)')
    parts.append('        driver.quit()')
    parts.append('')
    parts.append('if __name__ == "__main__":')
    parts.append('    run_test()')

    return '\n'.join(parts)
