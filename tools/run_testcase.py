"""Unified testcase runner for Selenium-based generated testcases.

Usage:
    python tools/run_testcase.py TC-1

It reads `data/testcases.json` and executes the steps for the given testcase id.
This avoids per-test standalone scripts and centralizes waiting/error-handling.
"""
import json
import sys
import logging
from pathlib import Path

from selenium_utils import (
    get_chrome_driver,
    local_path_to_uri,
    click_element,
    assert_present,
    fill_input,
)

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


DATA_DIR = Path(__file__).parents[1] / 'data'


def load_testcases(path: Path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


ACTION_MAP = {
    'assert_present': lambda drv, sel: assert_present(drv, sel),
    'click': lambda drv, sel: click_element(drv, sel),
    'fill': lambda drv, payload: fill_input(drv, payload.get('selector'), payload.get('value', '')),
}


def run_testcase(tc_id: str, headless: bool = False, base_url: str | None = None):
    tcs = load_testcases(DATA_DIR / 'testcases.json')
    tc = next((t for t in tcs if t.get('id') == tc_id), None)
    if tc is None:
        raise SystemExit(f'Testcase {tc_id} not found in {DATA_DIR / "testcases.json"}')

    # Use the source file if present, otherwise allow base_url override
    source_file = tc.get('source_file')
    if source_file:
        url = local_path_to_uri(DATA_DIR / 'html' / source_file)
    elif base_url:
        url = base_url
    else:
        raise SystemExit('No source_file in testcase and no base_url provided')

    driver = get_chrome_driver(headless=headless)
    try:
        driver.get(url)
        # iterate steps
        steps = tc.get('steps', [])
        for step in steps:
            action = step.get('action')
            selector = step.get('selector')
            log.info('Executing %s on %s', action, selector)
            if action == 'fill':
                # fill may have structure; support both
                if isinstance(step.get('selector'), str):
                    fill_input(driver, step['selector'], step.get('value', ''))
                else:
                    fill_input(driver, step.get('selector', ''), step.get('value', ''))
            else:
                fn = ACTION_MAP.get(action)
                if not fn:
                    log.warning('Unsupported action: %s', action)
                    continue
                # for click/assert_present, pass driver and selector
                fn(driver, selector)
        log.info('Testcase %s completed', tc_id)
    finally:
        driver.quit()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python tools/run_testcase.py TC-1 [--headless] [base_url]')
        raise SystemExit(1)
    tc = sys.argv[1]
    headless = '--headless' in sys.argv
    base_url = None
    # optional third arg as base_url
    if len(sys.argv) >= 3 and not sys.argv[2].startswith('--'):
        base_url = sys.argv[2]
    run_testcase(tc, headless=headless, base_url=base_url)
