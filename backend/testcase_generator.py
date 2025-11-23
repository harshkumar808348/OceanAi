from typing import List, Dict, Any
from .html_parser import build_css_selector_from_element
from .kb import query_kb
from .config import TESTCASES_PATH
import json


def extract_expectations_from_hits(hits: List[Dict[str, Any]], element: Dict[str, Any]) -> List[Dict[str, Any]]:
    expectations = []
    elem_text = (element.get('text') or '').lower()
    elem_name = (element.get('name') or '') .lower()
    elem_id = (element.get('id') or '').lower()

    for h in hits:
        s = h.get('sentence', '').lower()
        support = [h.get('sentence')]

        if any(k in s for k in ('click', 'button', 'press', 'primary action', 'login', 'submit')):
            expectations.append({'type': 'click', 'value': None, 'support': support})
            continue
        if any(k in s for k in ('accept', 'input', 'enter', 'type', 'required', 'username', 'password')):
            expectations.append({'type': 'type', 'value': '<VALID_VALUE>', 'support': support})
            continue
        if any(k in s for k in ('navigate', 'navigates', 'redirect', 'go to', 'opens', 'dashboard')):
            if 'dashboard' in s:
                expectations.append({'type': 'assert_url_contains', 'value': 'dashboard', 'support': support})
            else:
                expectations.append({'type': 'assert_url_contains', 'value': None, 'support': support})
            continue
        if 'labeled' in s or 'label' in s or '`' in s:
            import re
            m = re.search(r'`([^`]+)`', s)
            label = m.group(1) if m else None
            expectations.append({'type': 'assert_text', 'value': label or elem_text or elem_name or elem_id, 'support': support})
            continue
        if any(k in s for k in ('present', 'visible', 'available', 'clickable', 'displayed')):
            expectations.append({'type': 'assert_present', 'value': None, 'support': support})
            continue
        if any(k in s for k in ('disabled', 'readonly')):
            expectations.append({'type': 'assert_disabled', 'value': None, 'support': support})
            continue

    dedup = {}
    for e in expectations:
        t = e['type']
        if t not in dedup:
            dedup[t] = {'type': t, 'value': e.get('value'), 'support': list(e.get('support', []))}
        else:
            dedup[t]['support'].extend(e.get('support', []))

    return list(dedup.values())


def generate_testcases_from_html(html_dir: str, min_score: float = 0.1) -> List[Dict[str, Any]]:
    """Generate testcases from HTML files using KB hits.
    
    Returns a list of testcases. Raises error if KB is not built or no HTML files.
    """
    import os
    from .html_parser import parse_html_file
    from .config import KB_PATH, SENTENCE_INDEX_PATH
    
    # Check if KB is built
    if not os.path.exists(KB_PATH) or not os.path.exists(SENTENCE_INDEX_PATH):
        raise RuntimeError(
            'Knowledge Base not built yet. '
            'Please build the KB first: POST /build_kb'
        )
    
    # Check if there are any HTML files
    html_files = []
    for root, _, files in os.walk(html_dir):
        html_files.extend([
            os.path.join(root, fn) for fn in files
            if fn.lower().endswith(('.html', '.htm'))
        ])
    
    if not html_files:
        raise RuntimeError(
            f'No HTML files found in {html_dir}. '
            'Please ingest HTML files first: POST /ingest'
        )
    
    all_testcases = []
    case_id = 1
    for path in html_files:
        relpath = os.path.relpath(path, html_dir)
        elements = parse_html_file(path)
        for el in elements:
            queries = []
            if el.get('text'):
                queries.append(el['text'])
            if el.get('name'):
                queries.append(el['name'])
            if el.get('id'):
                queries.append(el['id'])
            if el.get('data_test'):
                queries.append(el['data_test'])
            queries.append(el.get('tag'))
            q = ' '.join([str(x) for x in queries if x]).strip()
            if not q:
                continue

            hits = query_kb(q, top_n=6)
            hits = [h for h in hits if h.get('score', 0) >= min_score]
            if not hits:
                continue

            expectations = extract_expectations_from_hits(hits, el)
            if not expectations:
                continue

            selector = build_css_selector_from_element(el, html_path=path)

            title = f"Test {el['tag']} {el.get('id') or el.get('name') or (el.get('text') or '')[:30]}"

            steps = []
            viewpoints = []

            for exp in expectations:
                etype = exp['type']
                val = exp.get('value')
                support = exp.get('support', [])

                if etype == 'assert_present':
                    steps.append({'action': 'assert_present', 'selector': selector, 'support': support})
                    viewpoints.append({'viewpoint': 'presence', 'support': support})
                elif etype == 'click':
                    steps.append({'action': 'assert_present', 'selector': selector, 'support': support})
                    steps.append({'action': 'click', 'selector': selector, 'support': support})
                    viewpoints.append({'viewpoint': 'clickable', 'support': support})
                elif etype == 'type':
                    steps.append({'action': 'assert_present', 'selector': selector, 'support': support})
                    steps.append({'action': 'type', 'selector': selector, 'value': val, 'support': support})
                    if any('submit' in s.lower() or 'enter' in s.lower() for s in support):
                        steps.append({'action': 'submit', 'selector': 'form', 'support': support})
                    viewpoints.append({'viewpoint': 'input', 'support': support})
                elif etype == 'assert_text':
                    steps.append({'action': 'assert_text', 'selector': selector, 'value': val, 'support': support})
                    viewpoints.append({'viewpoint': 'label_or_text', 'support': support})
                elif etype == 'assert_disabled':
                    steps.append({'action': 'assert_disabled', 'selector': selector, 'support': support})
                    viewpoints.append({'viewpoint': 'disabled_state', 'support': support})
                elif etype == 'assert_url_contains':
                    steps.append({'action': 'assert_url_contains', 'value': val, 'support': support})
                    viewpoints.append({'viewpoint': 'navigation', 'support': support})

            testcase = {
                'id': f"TC-{case_id}",
                'title': title,
                'source_file': relpath,
                'element': el,
                'selector': selector,
                'steps': steps,
                'viewpoints': viewpoints,
                'grounding': hits,
            }
            all_testcases.append(testcase)
            case_id += 1

    with open(TESTCASES_PATH, 'w', encoding='utf-8') as f:
        json.dump(all_testcases, f, ensure_ascii=False, indent=2)

    return all_testcases
