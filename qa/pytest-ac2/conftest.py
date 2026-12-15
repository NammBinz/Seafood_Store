import os
import re
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# Mở Chrome ở chế độ ẩn cho từng test, giữ lại driver để chụp ảnh khi lỗi rồi đóng Chrome sau test.
@pytest.fixture
def browser(request):
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--no-proxy-server')
    options.page_load_strategy = 'eager'
    driver_path = os.environ.get('CHROMEDRIVER_PATH')
    driver = webdriver.Chrome(options=options, service=Service(driver_path) if driver_path else Service())
    driver.set_page_load_timeout(30)
    request.node.browser = driver
    yield driver
    driver.quit()


# Mở trang cửa hàng theo địa chỉ QA đã cấu hình và chờ ô từ khóa hiển thị trước khi test.
@pytest.fixture
def shop(browser):
    base = os.environ.get('QA_BASE_URL', 'http://localhost:8081').rstrip('/')
    browser.get(base + '/shop')
    WebDriverWait(browser, 15).until(EC.visibility_of_element_located((By.NAME, 'keyword')))
    return browser


# Đọc kết quả pytest và lưu ảnh theo tên test nếu phần thực thi của test thất bại.
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == 'call' and report.failed and hasattr(item, 'browser'):
        folder = Path(os.environ.get('QA_REPORT_DIR', 'qa/results/pytest-ac2')) / 'screenshots'
        folder.mkdir(parents=True, exist_ok=True)
        name = re.sub(r'[^A-Za-z0-9_-]', '_', item.name)
        item.browser.save_screenshot(str(folder / (name + '.png')))
