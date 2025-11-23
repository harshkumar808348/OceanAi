from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path
import logging

log = logging.getLogger(__name__)


def get_chrome_driver(headless: bool = False, window_size: str = "1200,900"):
    from selenium.webdriver.chrome.options import Options

    options = Options()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
    if window_size:
        options.add_argument(f"--window-size={window_size}")
    # keep downloads and other defaults minimal
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver


def local_path_to_uri(path: str) -> str:
    return Path(path).expanduser().resolve().as_uri()


def wait_for_element(driver, by, selector, timeout=10):
    if by == By.CSS_SELECTOR:
        return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
    if by == By.ID:
        return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.ID, selector)))
    if by == By.NAME:
        return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.NAME, selector)))
    # fallback to css
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))


def find_element_safe(driver, selector: str, prefer='id', timeout=5):
    """Heuristic find: prefer ID, then CSS selector, then name."""
    try:
        if prefer == 'id' and not selector.startswith(('#', '.', '[', '/')):
            return wait_for_element(driver, By.ID, selector, timeout=timeout)
    except Exception:
        pass
    # try direct css
    try:
        return wait_for_element(driver, By.CSS_SELECTOR, selector, timeout=timeout)
    except Exception:
        pass
    # try name
    try:
        return wait_for_element(driver, By.NAME, selector, timeout=timeout)
    except Exception:
        pass
    raise RuntimeError(f'Element not found for selector: {selector}')


def click_element(driver, selector: str, timeout=5):
    el = find_element_safe(driver, selector, timeout=timeout)
    el.click()


def assert_present(driver, selector: str, timeout=5):
    try:
        _ = find_element_safe(driver, selector, timeout=timeout)
        return True
    except Exception as e:
        raise AssertionError(f'Expected element present but not found: {selector} ({e})')


def fill_input(driver, selector: str, value: str, timeout=5):
    el = find_element_safe(driver, selector, timeout=timeout)
    el.clear()
    el.send_keys(value)
