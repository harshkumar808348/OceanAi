"""Validation harness for the Testing Brain pipeline.

Usage: run from the project root with the virtualenv activated.
    python tools/validate_pipeline.py

What it does:
- Calls backend endpoints to build KB, generate testcases, and generate scripts
- Verifies testcases are grounded (grounding non-empty)
- Verifies selectors match at least one element in the corresponding HTML file
- Verifies scripts were created and contain webdriver-manager import
"""
import os
import sys
import time
import requests
from bs4 import BeautifulSoup

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BACKEND = os.environ.get('TESTING_BRAIN_BACKEND', 'http://127.0.0.1:8000')


def call_post(path, params=None):
    url = BACKEND.rstrip('/') + path
    print('POST', url)
    r = requests.post(url, params=params or {})
    r.raise_for_status()
    return r.json()


def call_get(path):
    url = BACKEND.rstrip('/') + path
    print('GET', url)
    r = requests.get(url)
    r.raise_for_status()
    return r.json()


def verify_selector_matches(html_path, selector):
    html = open(html_path, 'r', encoding='utf-8', errors='ignore').read()
    soup = BeautifulSoup(html, 'lxml')
    try:
        found = soup.select(selector)
        return len(found) > 0
    except Exception:
        # selector could be a tag or malformed; attempt simple heuristics
        # if selector starts with '#', try id
        if selector.startswith('#'):
            return bool(soup.find(id=selector[1:]))
        if selector.startswith('[name'):
            import re
            m = re.search(r'name="(.+?)"', selector)
            if m:
                return bool(soup.find(attrs={'name': m.group(1)}))
        return False


def main():
    print('Validation harness starting; backend =', BACKEND)

    # 1) Build KB
    try:
        res = call_post('/build_kb')
        print('build_kb:', res)
    except Exception as e:
        print('Error building KB:', e)
        sys.exit(2)

    time.sleep(0.5)

    # 2) Generate testcases
    try:
        res = call_post('/generate_testcases')
    except Exception as e:
        print('Error generating testcases:', e)
        sys.exit(3)

    n = res.get('n_testcases', 0)
    print('Generated testcases:', n)
    if n == 0:
        print('No testcases generated. Check that docs and HTML were ingested and KB contains sentences.')
        sys.exit(4)

    failures = 0
    testcases = res.get('testcases', [])
    for tc in testcases:
        tcid = tc.get('id')
        src = tc.get('source_file')
        grounding = tc.get('grounding') or []
        if not grounding:
            print(f'FAIL {tcid}: no grounding found')
            failures += 1
            continue

        # check selectors point to elements
        for step in tc.get('steps', []):
            sel = step.get('selector')
            if not sel or sel == 'form':
                # skip generic form selector presence test
                continue
            html_path = os.path.join(ROOT, 'data', 'html', src)
            if not os.path.exists(html_path):
                print(f'FAIL {tcid}: source HTML {html_path} not found')
                failures += 1
                break
            ok = verify_selector_matches(html_path, sel)
            if not ok:
                print(f'FAIL {tcid}: selector "{sel}" did not match any element in {src}')
                failures += 1
                break

    # 3) Generate scripts
    try:
        res = call_post('/generate_script')
    except Exception as e:
        print('Error generating scripts:', e)
        sys.exit(5)

    scripts = res.get('generated', [])
    print('Generated scripts:', scripts)
    if not scripts:
        print('No scripts generated')
        sys.exit(6)

    for path in scripts:
        if not os.path.exists(path):
            print('FAIL: script file not found:', path)
            failures += 1
            continue
        text = open(path, 'r', encoding='utf-8', errors='ignore').read()
        if 'webdriver_manager' not in text and 'ChromeDriverManager' not in text:
            print('WARN: script has no webdriver-manager usage (may need driver installed):', path)

    if failures:
        print('Validation finished: FAILURES=', failures)
        sys.exit(10)
    else:
        print('Validation finished: ALL CHECKS PASSED')
        sys.exit(0)


if __name__ == '__main__':
    main()
