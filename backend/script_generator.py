from typing import Dict, Any
from .selenium_template import render_script
import os
from .config import SCRIPTS_DIR


def generate_selenium_script(testcase: Dict[str, Any], output_dir: str = SCRIPTS_DIR, base_url: str = None) -> str:
    os.makedirs(output_dir, exist_ok=True)
    filename = f"TC-{testcase.get('id', 'unknown')}.py"
    path = os.path.join(output_dir, filename)
    script = render_script(testcase, base_url=base_url)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(script)
    return path
