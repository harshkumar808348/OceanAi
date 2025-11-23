from typing import List, Dict, Any
from bs4 import BeautifulSoup
from .io import read_text_file


def parse_html_file(path: str) -> List[Dict[str, Any]]:
    html = read_text_file(path)
    soup = BeautifulSoup(html, 'lxml')
    elements = []

    for el in soup.find_all(['a', 'button', 'input', 'select', 'textarea', 'form', 'label']):
        tag = el.name
        el_id = el.get('id')
        el_name = el.get('name')
        el_text = (el.get_text() or '').strip()
        data_test = el.get('data-testid') or el.get('data-test')

        selector = None
        if data_test:
            selector = f"[data-testid=\"{data_test}\"]"
        elif el_id:
            selector = f"#{el_id}"
        elif el_name:
            selector = f"[name=\"{el_name}\"]"
        else:
            selector = tag

        elements.append({
            'tag': tag,
            'id': el_id,
            'name': el_name,
            'text': el_text,
            'data_test': data_test,
            'selector': selector,
            'attributes': dict(el.attrs),
        })

    return elements


def choose_best_selector(element: Dict[str, Any]) -> str:
    if element.get('id'):
        return f"#{element['id']}"
    if element.get('name'):
        return f"[name=\"{element['name']}\"]"
    if element.get('data_test'):
        return f"[data-testid=\"{element['data_test']}\"]"
    return element.get('selector') or element.get('tag')


def build_css_selector_from_element(element: Dict[str, Any], html_path: str = None) -> str:
    sel = choose_best_selector(element)
    if sel and (sel.startswith('#') or sel.startswith('[')):
        return sel

    if html_path:
        try:
            html = read_text_file(html_path)
            soup = BeautifulSoup(html, 'lxml')
            attrs = element.get('attributes', {})
            tag = element.get('tag') or ''
            parts = [tag]
            for a in ('type', 'name', 'placeholder', 'value', 'for'):
                if attrs.get(a):
                    parts.append(f'[{a}="{attrs.get(a)}"]')
            if len(parts) > 1:
                candidate = ''.join(parts)
                try:
                    found = soup.select(candidate)
                    if len(found) == 1:
                        return candidate
                except Exception:
                    pass

            if attrs.get('id'):
                return f"#{attrs.get('id')}"
            if attrs.get('name'):
                return f"[name=\"{attrs.get('name')}\"]"
            text = (element.get('text') or '').strip()
            if text:
                el = soup.find(lambda t: t.name == tag and text in (t.get_text() or ''))
                if el:
                    parent = el.parent
                    idx = 1
                    for sib in parent.find_all(el.name, recursive=False):
                        if sib is el:
                            break
                        idx += 1
                    par = parent.name or 'body'
                    return f"{par} > {tag}:nth-of-type({idx})"
        except Exception:
            pass

    return sel or element.get('tag')
